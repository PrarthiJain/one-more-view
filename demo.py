import argparse
import json
from pathlib import Path

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Find every tile consistent with a set of line scans.')
    parser.add_argument('input', type=Path, nargs='?', default=Path(__file__).with_name('sample.json'))
    parser.add_argument('--remote', action='store_true', help='Use your deployed Runpod queue')
    args = parser.parse_args()
    data = json.loads(args.input.read_text())
    if args.remote:
        import runpod
        result = runpod.Queue(app="one-more-view", name="plan_scan").remote(job=data)
    else:
        from tomography import solve
        result = solve(data)
    print(json.dumps(result, indent=2))
