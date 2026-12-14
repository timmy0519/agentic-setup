#!/usr/bin/env python3
"""Stamp routine checks with the version of the page they ran on. The agent says which checks ran; the script says on what.
usage: check.py data.json "Cold read" ["Fact check" ...]              the named checks ran on this content
       check.py data.json "Fact check" --carry mechanical|unrelated "why"   an older result still holds for this content
       check.py data.json                                              show every stamp"""
import json, sys, datetime
import stamps

def main(a):
    path, rest = a[0], a[1:]
    d = json.load(open(path)); v = stamps.record(path, d); st = stamps.load(path)
    if '--carry' in rest:
        i = rest.index('--carry'); names, kind, why = rest[:i], rest[i + 1], ' '.join(rest[i + 2:])
        if kind not in ('mechanical', 'unrelated'): sys.exit('--carry takes mechanical (only wording or layout changed) or unrelated (the change is outside what this check covers)')
        if len(why) < 20: sys.exit('say what changed and why this check still holds (20 characters or more)')
        for n in names:
            if n not in st['checks']: sys.exit(f'{n}: never ran, nothing to carry')
            st['checks'][n].setdefault('carried', {})[str(v)] = f'{kind} update: {why}'
    else:
        for n in rest: st['checks'][n] = {'v': v, 'at': datetime.datetime.now().isoformat(timespec='minutes')}
    json.dump(st, open(stamps.side(path), 'w'), indent=1)
    for n, s in stamps.status(path, d, list(st['checks'])).items():
        print(f"{n}: {s['state']}" + (f" (ran on v{s['v']}, page is v{s['cur']})" if 'v' in s else '') + (f" · {s['why']}" if s.get('why') else ''))

if __name__ == '__main__': main(sys.argv[1:])
