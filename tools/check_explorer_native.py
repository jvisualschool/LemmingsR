"""Exercise all motion families reachable in synthetic SDL scenes (#258)."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    ('builder', 'AssignBuilder', 400), ('builder', 'AssignDigger', 300),
    ('builder', 'AssignMiner', 500), ('basher', 'AssignBasher', 650),
    ('climber', 'AssignClimber', 1050), ('floater', 'AssignFloater', 1000),
    ('floater', None, 650), ('blocker', 'AssignBlocker', 300),
    ('bomber', 'AssignBomber', 350), ('exit', None, 500),
    ('water', None, 500), ('fire', None, 500), ('trap', None, 500),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', type=Path, default=ROOT/'target/release/lemmings-desktop')
    parser.add_argument('--output', type=Path, default=ROOT/'assets/local/issue-258-native-actions')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    environment = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
    rows = []
    for scene, skill, steps in CASES:
        name = scene+'-'+(skill or 'automatic')
        replay = args.output/(name+'.txt')
        replay.write_text(f'80 0 {skill} 0\n' if skill else '')
        command = [str(args.binary.resolve()), '--hd', '--hd-pack', str(ROOT/'assets/local/hd-runtime/atlas'),
            '--synthetic-'+scene, '--steps', str(steps), '--fast', '--render-every', '17']
        if skill:
            command += ['--replay', str(replay)]
        result = subprocess.run(command, cwd=ROOT, env=environment, capture_output=True, text=True, check=True)
        (args.output/(name+'.log')).write_text(result.stdout+result.stderr)
        summary = next(json.loads(line) for line in result.stdout.splitlines() if line.startswith('{"control_step"'))
        if summary['frames'] < 2:
            raise AssertionError('No SDL animation: '+name)
        rows.append(dict(name=name, status='PASS', **summary))
        print('PASS', name, flush=True)
    report = dict(status='PASS', pack_sha256=hashlib.sha256((ROOT/'assets/local/hd-runtime/assets.hdp').read_bytes()).hexdigest(),
        scenarios=rows, scope='Actual SDL software rendering with synthetic gameplay and skill assignment; not GPU performance or all-level completion')
    (args.output/'summary.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
