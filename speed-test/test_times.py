"""Tests of times.py on our recorded runs, and of pair.sh with stand-ins for both programs. No card, no scan.     python test_times.py"""
import contextlib
import csv
import io
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

import times

HERE = Path(__file__).resolve().parent


def printed(*argv):
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        times.main([*map(str, argv)])
    return said.getvalue()


class Recorded(unittest.TestCase):
    def test_the_figures_of_the_page(self):
        """The table "pair by pair" of SPEED.md: steady rate and seconds of every pair that counts."""
        page, said = (HERE.parent/'SPEED.md').read_text(), printed()
        first, second = said.split('second set')
        found = re.findall(r'^\| (First|Second) set, pair (\d)[^|]*\|[^|]*\| (\.\d\d) \| ([\d,]+) s \| ([\d,]+) s \|$', page, re.M)
        self.assertEqual(len(found), 6)
        for which, pair, ratio, ours, theirs in found:
            line = re.search(rf'  pair {pair} .*', dict(First=first, Second=second)[which])[0]
            self.assertEqual(line.split()[-4:-1], [ours, theirs, ratio])
        for part, median, medians in ((first, ['.43', '.53'], ['.47', '.58']), (second, ['.30', '.37'], ['.29', '.36'])):
            self.assertEqual(re.search('median of the pairs.*', part)[0].split()[-2:], median)
            self.assertEqual(re.search('ratio of the medians.*', part)[0].split()[-2:], medians)

    def test_three_streams(self):
        """The table "With three streams" of SPEED.md, and the first tries, from streams3.tsv."""
        page, said = (HERE.parent/'SPEED.md').read_text(), printed(HERE/'streams3.tsv')
        found = re.findall(r'^\| (\d) \(repeat\) \| (\.\d\d) \| ([\d,]+) s \| ([\d,]+) s \|$', page, re.M)
        self.assertEqual(len(found), 3)
        for k, ratio, ours, theirs in found:
            self.assertEqual(re.search(rf'  pair {k} .*', said)[0].split()[-4:-1], [ours, theirs, ratio])
        rows = [r.split('\t') for r in (HERE/'streams3.tsv').read_text().splitlines()[1:]]
        first = {who: [f'{float(r[6]):,.0f}' for r in rows if r[0].startswith('try') and r[3] == who] for who in ('inkroute', 'vesuvius-ink3d')}
        self.assertIn('took {} , {} and {} seconds with ours and {}, {} and {} with theirs'.replace(' ,', ',').format(*first['inkroute'], *first['vesuvius-ink3d']), page)
        self.assertEqual([r[10] for r in rows], ['no']*6+['yes']*6)

    def test_second_scroll(self):
        """The table of PHerc1447 in SPEED.md, void runs too, and the median, range and sums of the text, from runs1447.tsv."""
        page, said = (HERE.parent/'SPEED.md').read_text(), printed(HERE/'runs1447.tsv')
        with open(HERE/'runs1447.tsv', newline='') as f:
            rows = list(csv.DictReader(f, delimiter='\t'))
        self.assertEqual((len(rows), sum(r['counts'] == 'yes' for r in rows)), (16, 8))
        self.assertTrue(all(('void' in r['note']) == (r['counts'] == 'no') for r in rows))
        found = re.findall(r'^\| (w0\d\d_\d)( \(repeat\)|, first try|) \| (ours|theirs) \| slow only \| (yes|no)[^|]*\| (\.\d\d) \| (\d+) s \| (\d+) s \|', page, re.M)
        self.assertEqual(len(found), 8)
        for box, which, first, counts, ratio, ours, theirs in found:
            pair = [r for r in rows if r['pair'] == box and ('repeat' in r['run']) == ('repeat' in which)]
            self.assertEqual([r['counts'] for r in pair], [counts]*2)
            self.assertEqual(pair[0]['program'], dict(ours='inkroute', theirs='vesuvius-ink3d')[first])
            a, b = sorted(pair, key=lambda r: r['program'])
            self.assertEqual((times.up(times.steady(a)/times.steady(b)), f'{times.whole(a):.0f}', f'{times.whole(b):.0f}'), (ratio, ours, theirs))
        counted = sorted(q[4] for q in found if q[3] == 'yes')
        middle, sums = re.search('median of the pairs.*', said)[0].split()[-2], re.search('all pairs together.*', said)[0].split()[-2:]
        for text in (page,):
            self.assertIn('{} of theirs (median; {} to {}), and {} against {} seconds from start to exit on 4 of 6 boxes'.format(middle, counted[0], counted[-1], *sums), text)

    def test_second_scroll_without_the_pair_beside_another_program(self):
        """The paragraph on w058_2 in SPEED.md, from runs1447.tsv."""
        page = (HERE.parent/'SPEED.md').read_text()
        with open(HERE/'runs1447.tsv', newline='') as f:
            found = times.pairs(csv.DictReader(f, delimiter='\t'))
        a, b = found.pop('w058_2')
        self.assertIn('all through the pair', a['note'])
        loops, slower = sorted(int(q['loop_seconds']) for _, q in found.values()), sorted(times.steady(a)/times.steady(q) for q, _ in found.values())
        self.assertEqual({q['crops_read'] for _, q in [*found.values(), (a, b)]}, {'75'})
        self.assertIn(f'theirs spent {b["loop_seconds"]} seconds in its crop loop there, against {loops[0]} to {loops[-1]} on the other three boxes that count, each time for 75 crops '
                      f'({100*int(b["loop_seconds"])/loops[-1]-100:.0f} to {100*int(b["loop_seconds"])/loops[0]-100:.0f}% longer), while ours took {100*slower[0]-100:.0f} to {100*slower[-1]-100:.0f}% longer for each crop. The {times.up(times.steady(a)/times.steady(b))} is from this pair.', page)
        ratios = sorted(times.steady(p)/times.steady(q) for p, q in found.values())
        low, middle, high = map(times.up, ratios)
        sums = [f'{sum(times.whole(p[k]) for p in found.values()):,.0f}' for k in (0, 1)]
        self.assertIn(f'Without it the ratios are {low} to {high}, the median stays {middle}, and the whole runs are {sums[0]} against {sums[1]} seconds, just over one half.', page)
        self.assertIn('tilted in our favour', page)

    def test_second_scroll_without_the_box_below_chance(self):
        """The plain means of the boxes and the boxes on which ours is lower, from the table of SPEED.md."""
        page = (HERE.parent/'SPEED.md').read_text()
        boxes = {k: (float(a), float(b)) for k, a, b in re.findall(r'^\| (w0\d\d_\d)[^|]*\|.*\| (\.\d{4}) \| (\.\d{4}) \|$', page, re.M)}
        self.assertEqual(len(boxes), 6)
        self.assertLess(boxes['w060_2'][1], .5)
        means = [f'{sum(v[k] for v in part)/len(part):.4f}'[1:] for part in (list(boxes.values()), [v for q, v in boxes.items() if q != 'w060_2']) for k in (0, 1)]
        self.assertIn('it is {} with ours and {} with theirs, but {} and {} without w060_2'.format(*means), page)
        said = {k: '{:.4f} against {:.4f}'.format(*v).replace('0.', '.') for k, v in boxes.items()}
        self.assertIn('without w060_2. Then theirs is ahead.', page)
        self.assertEqual([k for k, (a, b) in boxes.items() if a < b], ['w060_1', 'w058_1'])
        self.assertIn(f'On two boxes ours is clearly lower: w058_1 ({said["w058_1"]}) and w060_1 ({said["w060_1"]}).', page)

    def test_auc_by_sheet_and_box(self):
        """auc.tsv: the figures of the page, and each sheet as large as its boxes together."""
        page, rows = (HERE.parent/'SPEED.md').read_text(), [r.split('\t') for r in (HERE/'auc.tsv').read_text().splitlines()[1:]]
        mean3 = [r for r in rows if r[3].startswith('mean over 3')]
        sheets, boxes = [r for r in mean3 if r[1] == 'all'], [r for r in mean3 if r[1] != 'all']
        self.assertEqual((len(sheets), len(boxes)), (3, 6))
        for s in sheets:
            self.assertEqual(int(s[2]), sum(int(b[2]) for b in boxes if b[0] == s[0]))
            self.assertIn(s[4][1:], page)
        self.assertEqual([f'{sum(float(s[k]) for s in sheets)/3:.4f}'[1:] for k in (4, 5)], ['.8534', '.8343'])
        self.assertEqual(sum(float(b[5]) > float(b[4]) for b in boxes), 4)
        self.assertIn('AUC {} against {} for theirs'.format(boxes[0][4][1:], boxes[0][5][1:]), page)

    def test_void_runs_are_in_the_table_and_do_not_count(self):
        rows = (HERE/'runs.tsv').read_text().splitlines()
        void = [r for r in rows if 'void' in r]
        self.assertEqual(sorted(r.split('\t')[0] for r in void), ['s1-ours', 's1-theirs', 't1-ours', 't1-theirs'])
        self.assertTrue(all(r.split('\t')[10] == 'no' for r in void))

    def test_every_row_agrees_with_its_log(self):
        logs = dict(re.findall(r'^==== (\S+)\n(.*?)(?=^====|\Z)', (HERE/'logs.txt').read_text(), re.M | re.S))
        for r in (HERE/'runs.tsv').read_text().splitlines()[1:]:
            name, *_, loop, read, _, _, _ = r.split('\t')
            last = [q for q in logs[name].splitlines() if q.startswith(('DONE', 'VOLUME_DONE'))][-1]
            self.assertIn(f'"seconds": {loop}', last)
            self.assertRegex(last, rf'"(read|predicted)": {read}\b')


class Pair(unittest.TestCase):
    def test_both_command_lines_and_the_table(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            for d in ('scan', 'theirs'):
                (t/d).mkdir()
            (t/'weights').touch()
            for name, last in (('ours', 'DONE {"seconds": 30.5, "read": 100}'), ('theirs', 'VOLUME_DONE {"skipped": 0, "predicted": 20, "seconds": 90}')):
                (t/name/'python' if name == 'theirs' else t/'python').write_text(f"#!/bin/bash\nsleep .2\necho \"$PWD\" \"$@\"\necho '{last}'\n")
            for f in (t/'python', t/'theirs/python'):
                f.chmod(0o755)

            def go(pair, first):
                return subprocess.run(['bash', HERE/'pair.sh', t/'scan', t/'weights', t/'theirs', t/'out', pair, first, *'1 2 3 4 5 6'.split()], capture_output=True, text=True,
                                      env=dict(PATH='/usr/bin:/bin', OURS_PYTHON=str(t/'python'), THEIRS_PYTHON=str(t/'theirs/python')))
            for pair, first in (('1', 'ours'), ('2', 'theirs')):
                done = go(pair, first)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertIn('not at the commit of our test', done.stdout)
            r = t.resolve()
            self.assertEqual((t/'out/1-ours.log').read_text().splitlines()[0], f'{HERE.parent/"entry"} -m inkroute {r}/scan {r}/out/1-ours.zarr --weights {r}/weights '
                             '--z0 1 --z1 2 --y0 3 --y1 4 --x0 5 --x1 6')
            self.assertEqual((t/'out/1-theirs.log').read_text().splitlines()[0], f'{r}/theirs run_volume.py {r}/scan {r}/out/1-theirs.zarr {r}/weights 1 2 3 4 5 6')
            self.assertEqual([q.split('\t')[0] for q in (t/'out/runs.tsv').read_text().splitlines()[1:]], ['1-ours', '1-theirs', '2-theirs', '2-ours'])
            ratio = 30.5/100/88**3*(26/24)**2/(90/20/128**3)
            self.assertEqual(re.search('median of the pairs.*', printed(t/'out/runs.tsv'))[0].split()[-2], times.up(ratio))
            (t/'out/3-ours.zarr').mkdir()
            self.assertEqual(go('3', 'ours').returncode, 1)


if __name__ == '__main__':
    unittest.main()
