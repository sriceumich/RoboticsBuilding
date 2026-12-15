"""Load the extracted module placements using Python's standard library."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(file):
    return json.loads(file.read_text(encoding='utf-8'))


def load_layout(key, *, hide=(), root=ROOT):
    """Return engine rows [local GLB filename, x, y, z, yaw_degrees]."""
    root = Path(root).resolve()
    plans = {p['id']:p for p in read(root/'catalogue.json')['plans']}
    source = (root/plans[key]['modules']).resolve(strict=True)
    source.relative_to(root)
    data = read(source)
    files = {}
    for name, entry in data['library'].items():
        path = (source.parent/entry['file']).resolve(strict=True)
        path.relative_to(root)
        files[name] = str(path)
    pieces = [[files[p['module']], *p['xyz'], p['rz']] for p in data['placements']
              if p['group'] not in hide]
    return dict(pieces=pieces, boxes=[])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    plans = read(ROOT/'catalogue.json')['plans']
    cli.add_argument('plan', nargs='?', choices=[p['id'] for p in plans])
    cli.add_argument('--hide', nargs='*', default=[], help='Omit named placement groups')
    args = cli.parse_args()
    if args.plan:
        print(json.dumps(load_layout(args.plan, hide=args.hide), indent=2))
    else:
        for p in plans:
            print(p['id'], p['title'])
