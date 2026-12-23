"""Render the bundled game's 120 cropped stage cards with its own HD renderer.

Run on a built game, never on a live session. Keep the resulting stage-maps
directory with the packaged game data and out of the source distribution.
"""
import argparse
import base64
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

RANKS = ('fun', 'tricky', 'taxing', 'mayhem')


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


# A single WebP per rank keeps the picker independent of the full HD downloads.
RENDER = """async () => {
    const {default: init, WebGame, WebAssets} = await import('./pkg/lemmings_web.js');
    const {loadBundled} = await import('./bundled.js');
    const {ProgressiveHdLoader} = await import('./progressive-hd.js');
    const {HdCanvas} = await import('./hd.js');
    const {frameStage} = await import('./stage-picker.js');
    await init();
    const files = await loadBundled(WebAssets, fetch, true);
    const game = new WebGame('builder', 'reference');
    game.load_original_rank(files, 'fun', 1);
    files.free();
    const loader = new ProgressiveHdLoader();
    const hd = new HdCanvas(game);
    const screen = document.createElement('canvas');
    screen.width = 1920;
    screen.height = 1080;
    const ctx = screen.getContext('2d', {willReadFrequently: true});
    window.renderRank = async rank => {
        const sheet = document.createElement('canvas');
        sheet.width = 6 * 480;
        sheet.height = 5 * 320;
        const output = sheet.getContext('2d', {alpha: false});
        output.imageSmoothingQuality = 'high';
        for (let i = 0; i < 30; i++) {
            const offset = frameStage(game, rank, i + 1);
            if (offset < 0 || offset > 80 || game.difficulty() !== rank || game.level() !== i + 1) {
                throw Error('Invalid stage crop ' + rank + ' ' + (i + 1));
            }
            await loader.load(game);
            hd.invalidate();
            hd.draw(ctx);
            output.drawImage(screen, offset * 6, 0, 1440, 960,
                (i % 6) * 480, Math.floor(i / 6) * 320, 480, 320);
        }
        return sheet.toDataURL('image/webp', 0.88).split(',')[1];
    };
}"""


def capture(root):
    from playwright.sync_api import sync_playwright

    dest = root / 'stage-maps'
    dest.mkdir(exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=root)) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            chrome = Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
            browser = pw.chromium.launch(executable_path=str(chrome) if chrome.is_file() else None)
            page = browser.new_page()
            page.goto(f'http://127.0.0.1:{server.server_port}/settings.html')
            page.evaluate(RENDER)
            for rank in RANKS:
                result = page.evaluate('rank => window.renderRank(rank)', rank)
                data = base64.b64decode(result, validate=True)
                if data[8:12] != b'WEBP':
                    raise ValueError(f'Invalid preview sheet for {rank}')
                (dest / f'{rank}.webp').write_bytes(data)
                print(f'{rank}: 30 maps, {len(data)} bytes', flush=True)
            browser.close()
        finally:
            server.shutdown()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('web_build', type=Path)
    capture(parser.parse_args().web_build.resolve())
