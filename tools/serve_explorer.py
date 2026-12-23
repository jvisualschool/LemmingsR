"""Serve the complete local Explorer game with a burst-safe localhost queue."""
import argparse
import errno
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Timer
from urllib.parse import urlsplit
from urllib.request import urlopen
import webbrowser

ROOT = Path(__file__).resolve().parents[1]


class GameServer(ThreadingHTTPServer):
    # Original game data loads 28 files concurrently; the default queue is only 5.
    request_queue_size = 128


# Stable development URLs can change after rebuilding while Chrome is still open.
class GameRequestHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        path = urlsplit(self.path).path
        if path.endswith(('/', '.html', '.css', '.js', '.json', '.wasm', '.hdi', '.hdp')):
            self.send_header('Cache-Control', 'no-cache')
        super().end_headers()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=ROOT/'assets/local/issue-258-web-game')
    parser.add_argument('--port', type=int, default=8081)
    parser.add_argument('--open', action='store_true')
    args = parser.parse_args()
    index = args.directory/'index.html'
    if not index.is_file():
        raise SystemExit('Missing complete web package: '+str(args.directory))
    url = f'http://127.0.0.1:{args.port}/'
    try:
        server = GameServer(('127.0.0.1', args.port), partial(GameRequestHandler, directory=args.directory))
    except OSError as error:
        if error.errno != errno.EADDRINUSE:
            raise
        try:
            with urlopen(url, timeout=2) as response:
                same_game = response.read(len(index.read_bytes())+1) == index.read_bytes()
        except OSError:
            same_game = False
        if not same_game:
            raise SystemExit('Port is occupied by another service; use --port.') from error
        print('Game already running: '+url)
        if args.open:
            webbrowser.open(url)
        return
    if args.open:
        Timer(.3, lambda: webbrowser.open(url)).start()
    print('Explorer game: '+url, flush=True)
    with server:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
