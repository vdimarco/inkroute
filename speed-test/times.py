"""The ratios of our speed test, worked out again from the table of all runs:     python times.py [RUNS.tsv]

runs.tsv, beside this file, has one row for each timed run of 22 December 2026, also for the runs that do not count. streams3.tsv and runs1447.tsv
have the same form: the runs with three streams, and those on PHerc1447. pair.sh writes a table of the same
form for runs of your own. Python 3.12, no other package.

Steady rate: the seconds in the crop loop for each crop read, divided by the volume that one step adds: 88 voxels a side in inkroute, 128 in
vesuvius-ink3d. Ours is multiplied by 1.174 = (26/24)^2, because on a wide scroll it reads some crops twice. All ratios are rounded up."""
import csv
import math
from pathlib import Path
from statistics import median
import sys

STEP = {'inkroute': (88, (26/24)**2), 'vesuvius-ink3d': (128, 1.)}


def steady(r):
    step, twice = STEP[r['program']]
    return float(r['loop_seconds'])/int(r['crops_read'])/step**3*twice


def whole(r):
    return float(r['seconds'])


def up(x):
    return f'{math.ceil(x*100-1e-9)/100:.2f}'.removeprefix('0')


def pairs(rows):
    """{pair: (ours, theirs)} of the runs that count."""
    out = {}
    for r in rows:
        if r['counts'] == 'yes':
            out.setdefault(r['pair'], {})[r['program']] = r
    return {k: (p['inkroute'], p['vesuvius-ink3d']) for k, p in sorted(out.items()) if len(p) == 2}


def main(argv):
    with open(argv[0] if argv else Path(__file__).with_name('runs.tsv'), newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    for name in dict.fromkeys(r['set'] for r in rows):
        found = pairs([r for r in rows if r['set'] == name])
        if not found:
            continue
        print(f'\n{name} set{"":<12}{"cores":<18}{"ours, s":>9}{"theirs, s":>11}{"steady rate":>13}{"whole run":>11}')
        for k, (a, b) in found.items():
            print(f'  pair {k:<14}{a["cores"]:<18}{whole(a):>9,.0f}{whole(b):>11,.0f}{up(steady(a)/steady(b)):>13}{up(whole(a)/whole(b)):>11}')
        print(f'  {"all pairs together":<37}{sum(whole(a) for a, _ in found.values()):>9,.0f}{sum(whole(b) for _, b in found.values()):>11,.0f}')
        for what, f in (('median of the pairs', lambda m: median(m(a)/m(b) for a, b in found.values())),
                        ('ratio of the medians', lambda m: median(m(a) for a, _ in found.values())/median(m(b) for _, b in found.values()))):
            print(f'  {what:<57}{up(f(steady)):>13}{up(f(whole)):>11}')
    print('\nRatios are ours over theirs: under 1, ours was faster.')


if __name__ == '__main__':
    main(sys.argv[1:])
