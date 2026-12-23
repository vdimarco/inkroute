"""Five faults that gave a wrong result without a word, or a crash. Made-up volumes and the stand-in of test_package.py; no card, weights or scan."""
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np
import zarr

from test_package import NAME, files, go, main, network, put, scan, stand_in, volume
import was_read

SHAPE = (300, 320, 340)


def said(root, out, *more, run=stand_in):
    """(exit code, or the text of the stop; what was written to stderr)"""
    err = io.StringIO()
    with mock.patch('sys.stderr', err):
        try:
            code = go(root, out, *more, run=run)
        except SystemExit as e:
            code = str(e)
    return code, err.getvalue()


def done(out):
    return json.loads((out/'finished.jsonl').read_text().splitlines()[-1])


def declare(root, **more):
    f = root/'0/.zarray'
    f.write_text(json.dumps(dict(json.loads(f.read_text()), **more)))


def zarr3(folder, a, **how):
    g = zarr.open_group(str(Path(folder)/NAME), mode='w', zarr_format=3)
    g.create_array('0', shape=a.shape, dtype='uint8', **{'fill_value': 0, 'chunks': (128,)*3, **how})[:] = a
    return Path(folder)/NAME


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = Path(self.tmp.name)


class FillValue(Case):
    def test_a_left_out_block_that_is_not_empty_stops_the_run(self):
        root, _ = scan(self.d, SHAPE, hole=(1, 1, 1))
        declare(root, fill_value=200)
        code, _ = said(root, self.d/'out')
        self.assertRegex(str(code), r'STOP: block \(1, 1, 1\).*200')
        self.assertFalse((self.d/'out/finished.jsonl').exists())
        code, err = said(root, self.d/'strict', '--missing', 'error')      # as before
        self.assertEqual(code, 4)
        self.assertIn('Missing: Block (1, 1, 1)', err)
        whole, _ = scan(self.d/'whole', SHAPE)
        shutil.copy(whole/'0/1/1/1', root/'0/1/1/1')                       # the copy is completed: the same command goes on
        self.assertEqual(go(root, self.d/'out'), 0)
        go(whole, self.d/'want')
        self.assertEqual(files(self.d/'out'), files(self.d/'want'))

    def test_in_a_shard_too(self):
        _, a = scan(self.d/'plain', SHAPE)
        a[128:256, 128:256, 128:256] = 200                                 # zarr leaves out a block that holds only the fill value
        root = zarr3(self.d, a, shards=(256,)*3, fill_value=200)
        self.assertRegex(str(said(root, self.d/'out')[0]), r'STOP: block \(1, 1, 1\).*200')

    def test_what_worked_works_as_before(self):
        whole, _ = scan(self.d/'whole', SHAPE)
        go(whole, self.d/'want')
        declare(whole, fill_value=200)                                     # every block is there: the fill value is never used
        self.assertEqual(said(whole, self.d/'out'), (0, ''))
        self.assertEqual(files(self.d/'out'), files(self.d/'want'))
        root, _ = scan(self.d, SHAPE, hole=(1, 1, 1))
        go(root, self.d/'zero')
        declare(root, fill_value=None)                                     # none declared: zarr reads 0
        self.assertEqual(said(root, self.d/'none')[0], 0)
        self.assertEqual(files(self.d/'none'), files(self.d/'zero'))
        self.assertEqual(done(self.d/'none')['blocks_taken_as_empty'], 1)


class NothingRead(Case):
    def cube(self, a):
        put(self.d/NAME, a)
        return self.d/NAME

    def test_no_crop_fits_inside(self):
        root = self.cube(np.full((260, 320, 320), 180, 'u1'))
        self.assertRegex(str(said(root, self.d/'out', '--inside')[0]), 'STOP: --inside: no crop')
        self.assertFalse((self.d/'out').exists())
        self.assertEqual(said(root, self.d/'all')[0], 0)                   # without --inside it is read
        self.assertGreater(done(self.d/'all')['read'], 0)

    def test_a_range_between_two_places_of_the_grid(self):
        root, _ = scan(self.d, (420, 380, 400))
        self.assertRegex(str(said(root, self.d/'a', '--z0', 1, '--z1', 351, '--inside')[0]), 'STOP: --inside: no crop')        # the crops begin at 0 and 88
        self.assertEqual(said(root, self.d/'b', '--z0', 1, '--z1', 352, '--inside')[0], 0)
        self.assertGreater(done(self.d/'b')['read'], 0)

    def test_a_scan_of_which_nothing_can_be_read(self):
        half = np.full((110,)*3, 180, 'u1')
        half[55:] = 0
        for n, a in enumerate((np.full((96,)*3, 180, 'u1'), half)):
            with self.subTest(n):
                self.d = Path(self.tmp.name)/str(n)
                root = self.cube(a)
                for _ in range(2):                                         # the second start finds everything marked as finished
                    code, err = said(root, self.d/'out')
                    self.assertEqual(code, 6)
                    self.assertIn('nothing of this scan was read', err)
                self.assertFalse((self.d/'out/finished.jsonl').exists())

    def test_empty_places_are_no_error_but_are_named(self):
        code, err = said(self.cube(np.zeros((300,)*3, 'u1')), self.d/'zero')
        self.assertEqual(code, 0)
        self.assertIn('no crop was read', err)
        self.d = self.d/'box'
        a = np.zeros((420, 380, 400), 'u1')
        a[:250, :250, :250], a[-1, -1, -1] = 180, 180                      # the far corner of a scan holds next to nothing
        root = self.cube(a)
        code, err = said(root, self.d/'corner', '--z0', 400, '--y0', 370, '--x0', 390, '--z1', 420)
        self.assertEqual((code, done(self.d/'corner')['read']), (0, 0))
        self.assertIn('no crop was read', err)
        self.assertEqual(said(root, self.d/'out')[1], '')
        self.assertEqual(said(root, self.d/'out'), (0, ''))                # a second start reads nothing, but the scores are there


class Names(Case):
    def test_zarr_3_under_every_name(self):
        plain, a = scan(self.d/'plain', SHAPE)
        go(plain, self.d/'want')
        for name, first, how in (
                ('slash', 'c/0/0/0', {}),
                ('dot', 'c.0.0.0', dict(chunk_key_encoding=dict(name='default', separator='.'))),
                ('old-dot', '0.0.0', dict(chunk_key_encoding=dict(name='v2', separator='.'))),
                ('old-slash', '0/0/0', dict(chunk_key_encoding=dict(name='v2', separator='/'))),
                ('shards', 'c/0/0/0', dict(shards=(256,)*3)),
                ('shards-dot', 'c.0.0.0', dict(shards=(256,)*3, chunk_key_encoding=dict(name='default', separator='.')))):
            with self.subTest(name):
                full = np.maximum(a, 1)                                    # zarr stores no block that holds only 0
                root = zarr3(self.d/name, full)
                go(root, self.d/name/'want')
                shutil.rmtree(root)
                root = zarr3(self.d/name, full, **how)
                self.assertTrue((root/'0'/first).is_file())
                self.assertEqual(said(root, self.d/name/'strict', '--missing', 'error'), (0, ''))
                self.assertEqual(said(root, self.d/name/'out'), (0, ''))
                self.assertEqual(done(self.d/name/'out')['blocks_taken_as_empty'], 0)
                for out in ('strict', 'out'):
                    self.assertEqual(files(self.d/name/out), files(self.d/name/'want'))
                (root/'0'/first).unlink()
                code, err = said(root, self.d/name/'lost', '--missing', 'error')
                self.assertEqual(code, 4)
                self.assertIn('Missing: Block (0, 0, 0)', err)
                self.assertEqual(said(root, self.d/name/'less')[0], 0)
                self.assertEqual(done(self.d/name/'less')['blocks_taken_as_empty'], 8 if 'shards' in name else 1)

    def test_a_block_left_out_of_a_shard_is_counted(self):
        _, a = scan(self.d/'plain', SHAPE)
        a = np.maximum(a, 1)
        a[128:256, 128:256, 128:256] = 0
        for where in ('start', 'end'):
            with self.subTest(where):
                codec = zarr.codecs.ShardingCodec(chunk_shape=(128,)*3, index_location=where)
                root = zarr3(self.d/where, a, chunks=(256,)*3, serializer=codec, compressors=None)
                self.assertEqual(said(root, self.d/where/'out')[0], 0)
                self.assertEqual(done(self.d/where/'out')['blocks_taken_as_empty'], 1)
                self.assertIn('Missing: Block (1, 1, 1)', said(root, self.d/where/'strict', '--missing', 'error')[1])


class Marks(Case):
    def test_a_number_that_no_run_writes_counts_as_no_mark(self):
        root, _ = scan(self.d, SHAPE)
        go(root, self.d/'want', '--z0', 100)                               # layers 1, 2 and 3
        for wrong in ('999999', '4', '0', '-7'):
            with self.subTest(wrong):
                out = self.d/f'out{wrong}'
                go(root, out, '--z0', 100)
                self.assertEqual((out/'progress/0-0').read_text(), '3')
                for f in (out/'0').rglob('[0-9]*'):
                    if f.is_file():
                        f.unlink()
                (out/'progress/0-0').write_text(wrong)
                self.assertEqual(go(root, out, '--z0', 100), 0)
                self.assertEqual(files(out), files(self.d/'want'))
                self.assertEqual((out/'progress/0-0').read_text(), '3')

    def test_a_right_mark_is_believed(self):
        root, _ = scan(self.d, SHAPE)
        go(root, self.d/'out')
        self.assertEqual(go(root, self.d/'out'), 0)
        self.assertEqual(done(self.d/'out')['crops'], 0)


class FullDisk(Case):
    def test_at_the_start(self):
        root, _ = scan(self.d, SHAPE)
        real, n = volume.os.fsync, 0
        for good in range(4):                                              # run.json, .zgroup, .zattrs, .zarray
            def fsync(f):
                nonlocal n
                n += 1
                if n > good:
                    raise OSError(28, 'No space left on device')
                return real(f)
            n = 0
            with self.subTest(good), mock.patch.object(volume.os, 'fsync', fsync):
                code, err = said(root, self.d/f'out{good}')
                self.assertEqual(code, 5)
                self.assertIn('the output cannot be written', err)
            self.assertEqual(go(root, self.d/f'out{good}'), 0)
        self.assertEqual(files(self.d/'out0'), files(self.d/'out3'))

    def test_at_the_last_line(self):
        root, _ = scan(self.d, SHAPE)
        go(root, self.d/'out')
        (self.d/'out/finished.jsonl').unlink()
        (self.d/'out/finished.jsonl').symlink_to('/dev/full')              # a real "No space left on device"
        code, err = said(root, self.d/'out')
        self.assertEqual(code, 5)
        self.assertIn('the output cannot be written', err)
        (self.d/'out/finished.jsonl').unlink()
        self.assertEqual(go(root, self.d/'out'), 0)

    def test_other_faults_are_not_called_a_full_disk(self):
        root, _ = scan(self.d, SHAPE)
        with mock.patch.object(network, 'load', side_effect=FileNotFoundError(2, 'No such file', 'reader-v3.pth')), self.assertRaises(FileNotFoundError):
            main.main([str(root), str(self.d/'out'), '--weights', 'none', '--device', 'cpu'])


def no_ink(cube, um, net, s, clock=None):
    """A reader that reads every crop and finds nothing: 0 is its answer."""
    v = stand_in(cube, um, net, s)
    return None if v is None else v*0


class ReadBefore(Case):
    """What an earlier start read counts, also if every score is 0 and no block is stored."""
    def stopped(self, root, out, corner):
        real = volume.Scan.crop

        def crop(q, lo, n):
            if tuple(lo) == corner:
                main.signal.raise_signal(main.signal.SIGTERM)
            return real(q, lo, n)
        with mock.patch.object(volume.Scan, 'crop', crop):
            self.assertEqual(said(root, out, run=no_ink)[0], 3)

    def finds_no_ink(self, root, out):
        code, err = said(root, out, run=no_ink)
        self.assertEqual(code, 0)
        self.assertNotIn('no crop was read', err)
        self.assertIn('crops were read', err)

    def test_a_finished_run_started_again(self):
        root, _ = scan(self.d, SHAPE)
        for _ in range(2):
            self.finds_no_ink(root, self.d/'out')
        (self.d/'out/finished.jsonl').unlink()                             # as after a kill between the last mark and the DONE line
        self.finds_no_ink(root, self.d/'out')

    def test_stopped_in_the_empty_part_and_gone_on(self):
        a = np.zeros((900, 290, 290), 'u1')
        a[:300] = 180
        put(self.d/NAME, a)
        self.stopped(self.d/NAME, self.d/'out', (704, 0, 0))
        for _ in range(2):
            self.finds_no_ink(self.d/NAME, self.d/'out')

    def test_full_disk_at_the_last_line_and_gone_on(self):
        root, _ = scan(self.d, SHAPE)
        self.stopped(root, self.d/'out', (0, 0, 0))
        (self.d/'out/finished.jsonl').symlink_to('/dev/full')
        self.assertEqual(said(root, self.d/'out', run=no_ink)[0], 5)
        (self.d/'out/finished.jsonl').unlink()
        self.finds_no_ink(root, self.d/'out')

    def test_output_that_is_gone_is_not_called_unread(self):
        root, _ = scan(self.d, SHAPE)
        go(root, self.d/'out')
        for k in range(4):
            shutil.rmtree(self.d/f'out/0/{k}')
        code, err = said(root, self.d/'out')
        self.assertEqual(code, 0)
        self.assertNotIn('no crop was read', err)
        self.assertIn('files of the output are gone', err)

    def test_too_small_in_parts(self):
        put(self.d/NAME, np.full((96,)*3, 180, 'u1'))
        codes = [said(self.d/NAME, self.d/'out', *p)[0] for p in (('--part', '1/2'), ('--part', '2/2'), (), ())]
        self.assertEqual(codes, [0, 0, 6, 6])

    def test_the_last_look_opens_only_what_is_stored(self):
        a = np.zeros((400,)*3, 'u1')
        a[390:, 390:, 390:] = 180                                          # beyond every crop that lies inside: these end at 352
        put(self.d/NAME, a)
        (self.d/NAME/'0/0/0/3').unlink()                                   # a block that no crop needs
        for name, fill, more in (('strict', 0, ('--missing', 'error')), ('fill', 9, ())):
            with self.subTest(name):
                declare(self.d/NAME, fill_value=fill)
                code, err = said(self.d/NAME, self.d/name, '--inside', *more)
                self.assertEqual(code, 6)
                self.assertIn('nothing of this scan was read', err)


class OtherNames(Case):
    def flat(self, root):
        for f in [f for f in (root/'0').rglob('*') if f.is_file() and f.name != '.zarray']:
            f.rename(root/'0'/'.'.join(f.relative_to(root/'0').parts))

    def test_blocks_under_names_that_the_description_does_not_give(self):
        one, _ = scan(self.d/'one', SHAPE)
        f = one/'0/.zarray'
        f.write_text(json.dumps({k: v for k, v in json.loads(f.read_text()).items() if k != 'dimension_separator'}))           # Zarr 2 without it means dots
        two, _ = scan(self.d/'two', SHAPE)
        self.flat(two)
        for root, wrong, right in ((one, '0/0/0', '0.0.0'), (two, '0.0.0', '0/0/0')):
            for how in ('fill', 'error'):
                with self.subTest(right=right, how=how):
                    code = str(said(root, self.d/f'{right[:2]}{how}'.replace('/', 's'), '--missing', how)[0])
                    self.assertIn('STOP: block', code)
                    self.assertIn(wrong, code)
                    self.assertIn(right, code)

    def test_a_lost_block_put_back_under_the_wrong_name(self):
        root, _ = scan(self.d, SHAPE)
        self.flat(root)
        declare(root, dimension_separator='.')
        go(root, self.d/'want')
        lost = root/'0/1.1.1'
        keep = lost.read_bytes()
        lost.unlink()
        self.assertIn('1.1.1', said(root, self.d/'error', '--missing', 'error')[1])
        (root/'0/1/1').mkdir(parents=True, exist_ok=True)
        (root/'0/1/1/1').write_bytes(keep)
        for how in ('fill', 'error'):
            with self.subTest(how):
                self.assertRegex(str(said(root, self.d/how, '--missing', how)[0]), r'STOP: block \(1, 1, 1\).*1\.1\.1.*1/1/1')
        (root/'0/1/1/1').rename(lost)
        for how in ('fill', 'error'):
            self.assertEqual(said(root, self.d/how, '--missing', how), (0, ''))
            self.assertEqual(files(self.d/how), files(self.d/'want'))


class ClosedShards(Case):
    def test_shards_that_cannot_be_looked_into(self):
        _, a = scan(self.d/'plain', SHAPE)
        whole = np.maximum(a, 1)
        C, S = zarr.codecs, dict(chunk_shape=(128,)*3)
        for name, codec, more in (('no-checksum', C.ShardingCodec(**S, index_codecs=[C.BytesCodec(endian='little')]), {}),
                                  ('nested', C.ShardingCodec(**S, codecs=[C.ShardingCodec(chunk_shape=(64,)*3)]), {}),
                                  ('packed', C.ShardingCodec(**S), dict(compressors=[C.GzipCodec(level=1)]))):
            for fill in (200, 0):
                a, n = whole.copy(), 192 if name == 'nested' else 256      # left out, as it holds only the fill value: one block, or a part of it that is a block of the inner shard
                a[128:n, 128:n, 128:n] = fill
                root = zarr3(self.d/f'{name}{fill}', a, **{'chunks': (256,)*3, 'serializer': codec, 'compressors': None, 'fill_value': fill, **more})
                for how in ('fill', 'error'):
                    with self.subTest(name, fill=fill, how=how):
                        out = self.d/f'{name}{fill}{how}'
                        code, err = said(root, out, '--missing', how)
                        if fill or how == 'error':
                            self.assertRegex(str(code), 'STOP: .*shards')
                            self.assertFalse(out.exists())
                        else:
                            self.assertEqual(code, 0)
                            self.assertIn('cannot be counted', err)
                            put(self.d/name/NAME, a)
                            go(self.d/name/NAME, self.d/name/'want')
                            self.assertEqual(files(out), files(self.d/name/'want'))


class Writing(Case):
    def test_a_part_that_cannot_be_removed_does_not_hide_the_write_error(self):
        root, _ = scan(self.d, SHAPE)
        real, n = volume.os.fsync, 0

        def fsync(f):
            nonlocal n
            n += 1
            if n > 8:
                raise OSError(5, 'Input/output error')
            return real(f)
        with mock.patch.object(volume.os, 'fsync', fsync), mock.patch.object(Path, 'unlink', side_effect=OSError(30, 'Read-only file system')):
            code, err = said(root, self.d/'out')
        self.assertEqual(code, 5)
        self.assertIn('No crop is at fault', err)
        self.assertEqual(go(root, self.d/'out'), 0)

    def test_no_right_to_write(self):
        root, _ = scan(self.d, SHAPE)
        (self.d/'shut').mkdir(mode=0o555)
        code, err = said(root, self.d/'shut/out')
        self.assertEqual(code, 5)
        self.assertIn('rights', err)

    def test_a_log_on_a_full_disk_is_no_fault_of_a_crop(self):
        root, _ = scan(self.d)                                             # over 100 crops: a line of progress, too
        go(root, self.d/'want')
        f = self.d/'child.py'
        f.write_text('import sys\nsys.path[:0] = sys.argv[1:3]\nimport test_package as t\nraise SystemExit(t.go(*sys.argv[3:5]))\n')
        for both in (False, True):
            with self.subTest(both=both), open('/dev/full', 'w') as full:
                out = self.d/f'out{both}'
                p = subprocess.run([sys.executable, '-B', str(f), str(main.HERE.parent), str(Path(__file__).resolve().parent), str(root), str(out)],
                                   stdout=full, stderr=full if both else subprocess.PIPE, text=True)
                self.assertEqual(p.returncode, 0)
                if not both:
                    self.assertEqual(p.stderr.count('log'), 1)
                    self.assertNotIn('FAILED', p.stderr)
                self.assertEqual(files(out), files(self.d/'want'))
                self.assertGreater(done(out)['read'], 0)

    def test_a_done_line_cut_in_half(self):
        root, _ = scan(self.d, SHAPE)
        go(root, self.d/'out')
        f = self.d/'out/finished.jsonl'
        f.write_text(f.read_text()[:60])
        self.assertEqual(said(root, self.d/'out'), (0, ''))
        self.assertEqual(done(self.d/'out')['crops'], 0)
        self.assertEqual(len(f.read_text().splitlines()), 2)
        with mock.patch('sys.stdout', io.StringIO()) as o:
            self.assertEqual(was_read.main([str(self.d/'out'), str(self.d/'mask')]), 0)
        self.assertIn('cut off', o.getvalue())
        self.assertIn('was_read', json.loads((self.d/'mask/.zattrs').read_text()))

    def test_killed_in_the_very_first_write(self):
        root, _ = scan(self.d, SHAPE)
        (self.d/'out').mkdir()
        (self.d/'out/.run.json.123.456.part').write_text('{"run"')
        self.assertEqual(go(root, self.d/'out'), 0)
        (self.d/'other').mkdir()
        (self.d/'other/.run.json').write_text('')
        self.assertRegex(str(said(root, self.d/'other')[0]), 'is not empty')


if __name__ == '__main__':
    unittest.main()
