"""Prepare the local WASM runtime and recorded level inputs for motion review."""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build_replays(output):
    # The licensed local game files stay in the ignored review output.
    web = ROOT/'assets/local/web'
    runtime = output/'runtime'
    runtime.mkdir(exist_ok=True)
    for name in ('result-panel.js', 'celebration.png', 'hd.js', 'bundled.js', 'download.js', 'progressive-hd.js', 'HD-WEB.json'):
        shutil.copyfile(web/name, runtime/name)
    for name in ('pkg', 'web-hd'):
        shutil.copytree(web/name, runtime/name, dirs_exist_ok=True)
    product = ROOT/'assets/local/issue-258-web-game'
    shutil.copyfile(product/'GAME-DATA.json', runtime/'GAME-DATA.json')
    shutil.copytree(product/'data', runtime/'data', dirs_exist_ok=True)
    cases = {}
    for path in sorted((ROOT/'assets/manifests').glob('solution_replay*.json')):
        cases.update({c['id']:c['input_text'] for c in json.loads(path.read_text())['cases'] if c['phase']=='Won'})
    (runtime/'inputs.json').write_text(json.dumps(cases, separators=(',', ':')))
