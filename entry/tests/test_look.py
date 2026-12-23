"""Tests of look.py on made-up volumes and made-up sheets.     python tests/test_look.py

The pictures are opened here by a few lines of their own, not by look.py."""
import contextlib
import io
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import example                                                             # noqa: E402
import example_segment                                                     # noqa: E402
import look                                                                # noqa: E402
import test_package as package                                             # noqa: E402   (the package's own runner with its stand-in for the network)
from inkroute import volume                                                # noqa: E402

C = 88


def tif(path, a, order='<', rows=None, tile=None, compression=1):
    """Writes a TIFF of one channel, in strips of `rows` rows or in tiles (height, width)."""
    h, w = a.shape
    a = a.astype(a.dtype.newbyteorder(order))
    if tile:
        th, tw = tile
        full = np.zeros((-(-h//th)*th, -(-w//tw)*tw), a.dtype)
        full[:h, :w] = a
        parts = [full[y:y+th, x:x+tw].tobytes() for y in range(0, h, th) for x in range(0, w, tw)]
        kind = [(322, [tw]), (323, [th])]
    else:
        parts = [a[y:y+(rows or h)].tobytes() for y in range(0, h, rows or h)]
        kind = [(278, [rows or h])]
    at = [8+sum(map(len, parts[:i])) for i in range(len(parts))]
    names = (324, 325) if tile else (273, 279)
    tags = sorted([(256, [w]), (257, [h]), (258, [8*a.dtype.itemsize]), (259, [compression]), (262, [1]), (277, [1]),
                   (339, [dict(u=1, i=2, f=3)[a.dtype.kind]]), *kind, (names[0], at), (names[1], [*map(len, parts)])])
    body, begin = b''.join(parts), 8+sum(map(len, parts))
    lists, table = b'', b''
    after = begin+2+12*len(tags)+4
    for t, v in tags:
        if len(v) == 1:
            table += struct.pack(order+'HHII', t, 4, 1, v[0])
        else:
            table += struct.pack(order+'HHII', t, 4, len(v), after+len(lists))
            lists += struct.pack(f'{order}{len(v)}I', *v)
    Path(path).write_bytes((b'II' if order == '<' else b'MM')+struct.pack(order+'HI', 42, begin)+body+struct.pack(order+'H', len(tags))+table+bytes(4)+lists)


def opened(path):
    """(pixels, colour table as 256 x 3, description) of a picture that look.py wrote."""
    b = Path(path).read_bytes()
    start, = struct.unpack_from('<I', b, 4)
    tag = {t: (n, v) for t, _, n, v in (struct.unpack_from('<HHII', b, start+2+12*i) for i in range(struct.unpack_from('<H', b, start)[0]))}
    w, h, at = (tag[t][1] for t in (256, 257, 273))
    assert len(b) == at+w*h, 'the file is as long as it says'
    table = np.frombuffer(b, '<u2', 768, tag[320][1]).reshape(3, 256).T//257 if 320 in tag else None
    return np.frombuffer(b, 'u1', w*h, at).reshape(h, w), table, b[tag[270][1]:tag[270][1]+tag[270][0]-1].decode()


def ink_volume(root, a, level='0', box=None, marks='all', stored=lambda k: True, **more):
    """An ink volume with the package's own writer and a run.json and progress files of the same form."""
    out = volume.Ink(root, a.shape, C, 8.64, {})
    n = [-(-s//C) for s in a.shape]
    for k in np.ndindex(*n):
        full = np.zeros((C,)*3, 'u1')
        own = a[tuple(slice(i*C, i*C+C) for i in k)]
        full[tuple(slice(0, s) for s in own.shape)] = own
        if stored(k):
            out.block(k, full)
    run = dict(level=level, box=box or [v for s in a.shape for v in (0, s)], inside=False, tower=24, settings=package.SETTINGS)
    (Path(root)/'run.json').write_text(json.dumps(dict(run={**run, **more})))
    if marks is not None:
        for name, last in ({'0-0': n[0]-1} if marks == 'all' else marks).items():
            volume.Ink.put(Path(root)/'progress'/name, str(last).encode())
    return Path(root)


def flat(z=40., rows=(10, 90), cols=(20, 120), gap=(10, 10), tilt=0.):
    """A plane sheet: rows run along y, columns along x. Grid points every gap[0] voxels down and gap[1] across. Returns points and scale."""
    y, x = np.arange(rows[0], rows[1]+1, gap[0]), np.arange(cols[0], cols[1]+1, gap[1])
    p = np.stack(np.broadcast_arrays(x, y[:, None], z+tilt*(x-cols[0])), -1).astype('f4')
    return p, (1/gap[1], 1/gap[0])


def ramp(shape=(100, 110, 140), by=(1., .5, .25), base=10.):
    """A volume that grows evenly along each axis: linear interpolation is exact, so the right answer can be written down."""
    z, y, x = np.indices(shape, sparse=True)
    return base+by[0]*z+by[1]*y+by[2]*x


class Case(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.at, self.n = Path(t.name), 0

    def segment(self, p, scale):
        self.n += 1
        example_segment.write(self.at/f's{self.n}.tifxyz', p, scale)
        return self.at/f's{self.n}.tifxyz'

    def look(self, ink, seg, *more):
        """Runs the program; returns the picture and what it printed. self.out is the path."""
        self.n += 1
        self.out, said = self.at/f'o{self.n}.tif', io.StringIO()
        with contextlib.redirect_stdout(said):
            self.assertEqual(look.main([str(ink), str(seg), str(self.out), *map(str, more)]), 0)
        return opened(self.out)[0], said.getvalue()

    def side(self, name):
        return opened(self.out.with_name(f'{self.out.stem}-{name}.tif'))[0]


class Files(Case):
    def test_reads_strips_tiles_and_both_byte_orders(self):
        a = np.random.default_rng(0).normal(100, 50, (70, 45)).astype('f4')
        for i, how in enumerate((dict(), dict(rows=7), dict(tile=(32, 16)), dict(order='>', rows=11), dict(order='>', tile=(16, 32)))):
            tif(self.at/f'{i}.tif', a, **how)
            np.testing.assert_array_equal(look.tiff(self.at/f'{i}.tif'), a, str(how))

    def test_reads_other_number_types(self):
        for i, t in enumerate(('u1', 'u2', 'i4', 'f8')):
            a = np.arange(60).reshape(6, 10).astype(t)
            tif(self.at/f'{i}.tif', a)
            np.testing.assert_array_equal(look.tiff(self.at/f'{i}.tif'), a)

    def test_refuses_compression_in_plain_words(self):
        tif(self.at/'c.tif', np.zeros((9, 9), 'f4'), compression=8)
        with self.assertRaisesRegex(SystemExit, 'without compression'):
            look.tiff(self.at/'c.tif')

    def test_damaged_and_missing_files(self):
        tif(self.at/'c.tif', np.zeros((9, 9), 'f4'))
        (self.at/'c.tif').write_bytes((self.at/'c.tif').read_bytes()[:200])
        for name, words in (('c.tif', 'cannot be read'), ('none.tif', 'is not there')):
            with self.assertRaisesRegex(SystemExit, words):
                look.tiff(self.at/name)

    def test_a_strip_or_tile_that_is_missing_or_short_is_refused(self):
        """A header can name more rows than the file holds. Such a file must never be drawn as if it were whole."""
        a = np.arange(24*20.).reshape(24, 20).astype('f4')
        for how, names in ((dict(rows=8), (273, 279)), (dict(tile=(16, 16)), (324, 325))):
            tif(self.at/'whole.tif', a, **how)
            b = (self.at/'whole.tif').read_bytes()
            start, = struct.unpack_from('<I', b, 4)
            at = {struct.unpack_from('<H', b, start+2+12*i)[0]: start+2+12*i for i in range(struct.unpack_from('<H', b, start)[0])}
            n, sizes = struct.unpack_from('<II', b, at[names[1]]+4)
            short, few = bytearray(b), bytearray(b)
            struct.pack_into('<I', short, sizes+4*(n-1), 4)                # the last part is said to hold one number only
            for t in names:
                struct.pack_into('<I', few, at[t]+4, n-1)                  # one part less than the size of the picture needs
            for bad in (short, few):
                (self.at/'bad.tif').write_bytes(bad)
                with self.assertRaisesRegex(SystemExit, 'strip or tile'):
                    look.tiff(self.at/'bad.tif')

    def test_colours_and_what_they_mean(self):
        p, s = flat()
        p[:3, :3] = -1
        self.look(ink_volume(self.at/'i', np.full((100, 110, 140), 77, 'u1'), box=[0, 100, 0, 110, 0, 90]), self.segment(p, s))
        a, table, note = opened(self.out)
        self.assertEqual(set(np.unique(a)), {0, 1, 77})
        self.assertEqual([tuple(map(int, table[v])) for v in (0, 1, 2, 77, 255)], [(0, 0, 0), (30, 60, 160), (120, 75, 20), (77, 77, 77), (255, 255, 255)])
        self.assertIn('1 not read', note)

    def test_does_not_overwrite(self):
        ink, seg = ink_volume(self.at/'i', np.full((100, 110, 140), 7, 'u1')), self.segment(*flat())
        self.look(ink, seg)
        with self.assertRaisesRegex(SystemExit, 'exists'):
            look.main([str(ink), str(seg), str(self.out)])


class Surface(Case):
    def test_a_plane_with_another_grid_step_down_than_across(self):
        """scale = [across, down], as in meta.json. Every pixel is one voxel; the value is known from the place alone."""
        ink = ink_volume(self.at/'i', np.rint(ramp(by=(1, 2, 0), base=0)).astype('u1'))
        got, _ = self.look(ink, self.segment(*flat(gap=(5, 20))), '--voxels', 0)
        self.assertEqual(got.shape, (17*5, 6*20))
        np.testing.assert_array_equal(got[:81, :101], np.broadcast_to((40+2*(10+np.arange(81)))[:, None], (81, 101)))
        self.assertFalse(got[81:].any() or got[:, 101:].any())             # beyond the last grid point there is no surface

    def test_mean_largest_and_number_of_voxels(self):
        level = np.array([0, 9, 50, 20, 100, 60, 7, 200, 3, 90], 'u1')     # the value at each height
        a = np.broadcast_to(level[np.arange(100) % 10][:, None, None], (100, 110, 140))
        ink, seg = ink_volume(self.at/'i', a), self.segment(*flat(z=44))
        for more, want in (((), level[1:8].mean()), (('--voxels', 1), level[3:6].mean()), (('--voxels', 0), 100), (('--largest',), 200),
                           (('--voxels', 2, '--largest'), 100)):
            got, _ = self.look(ink, seg, *more)
            self.assertEqual(got[5, 5], np.rint(want), more)

    def test_near_is_towards_the_viewer_and_far_is_away(self):
        """Rows along y and columns along x: right x down points to higher z."""
        a = np.zeros((100, 110, 140), 'u1')
        a[:44], a[44], a[45:] = 40, 100, 160
        ink, seg = ink_volume(self.at/'i', a), self.segment(*flat(z=44))
        got, _ = self.look(ink, seg, '--both')
        self.assertEqual((got[5, 5], self.side('near')[5, 5], self.side('far')[5, 5]), (100, 55, 145))
        p, s = flat(z=44)
        self.look(ink, self.segment(p[:, ::-1], s), '--both')              # the mirrored sheet shows its other side
        self.assertEqual((self.side('near')[5, 5], self.side('far')[5, 5]), (145, 55))

    def test_the_depths_follow_a_slanted_sheet(self):
        """On a sheet at 45 degrees the seven depths lie along its normal, one voxel apart, so in z they are .707 apart."""
        z, _, x = np.indices((130, 110, 140), sparse=True)
        away = (z-40-(x-20.))/np.sqrt(2)                                   # distance from the sheet
        a = np.broadcast_to(np.clip(100+20*away, 0, 255), (130, 110, 140))
        got, _ = self.look(ink_volume(self.at/'i', np.rint(a).astype('u1')), self.segment(*flat(cols=(20, 100), tilt=1.)), '--both')
        self.assertTrue(abs(got[5:60, 5:70].astype(int)-100).max() <= 1)
        self.assertTrue(abs(self.side('far')[5:60, 5:70].astype(int)-130).max() <= 1)
        self.assertTrue(abs(self.side('near')[5:60, 5:70].astype(int)-70).max() <= 1)

    def test_a_crop_is_a_part_of_the_whole(self):
        ink, seg = ink_volume(self.at/'i', np.rint(ramp()).astype('u1')), self.segment(*flat(tilt=.3))
        whole, _ = self.look(ink, seg)
        part, _ = self.look(ink, seg, '--crop', 13, 70, 31, 95)
        np.testing.assert_array_equal(part, whole[13:70, 31:95])
        with self.assertRaisesRegex(SystemExit, 'not a part'):
            self.look(ink, seg, '--crop', 0, 5000, 0, 5)

    def test_invalid_points_leave_a_hole_and_nothing_else(self):
        p, s = flat()
        whole, _ = self.look(ink := ink_volume(self.at/'i', np.rint(ramp()).astype('u1')), self.segment(p, s))
        for mark in (-1, np.nan):
            q = p.copy()
            q[4, 5] = mark
            got, said = self.look(ink, self.segment(q, s))
            hole = np.zeros(got.shape, bool)
            hole[30:50, 40:60] = True                                      # the four squares around the point
            np.testing.assert_array_equal(got[31:50, 41:60], 0)
            np.testing.assert_array_equal(got[~hole], whole[~hole])
            self.assertIn(f'of {int((got > 0).sum())} pixels', said)

    def test_a_jump_in_the_segment_never_reads_one_huge_cube(self):
        a = np.zeros((90, 90, 1700), 'u1')
        a[:] = 50
        p, s = flat(rows=(10, 60), cols=(20, 80))
        p[:, 3:, 0] += 1500
        ink, sizes, crop = ink_volume(self.at/'i', a, marks={'0-0': 1}), [], look.Scan.crop

        def watched(self, lo, size):
            sizes.append(size)
            return crop(self, lo, size)
        with mock.patch.object(look.Scan, 'crop', watched):
            got, _ = self.look(ink, self.segment(p, s), '--voxels', 0)
        self.assertLessEqual(max(sizes), look.WIDEST)
        self.assertLessEqual(look.WIDEST, 512)
        self.assertEqual(set(np.unique(got[:51, :61])), {50})


class Places(Case):
    def test_a_coarser_level(self):
        """The volume is level 1, the segment is in voxels of level 0. Voxel i of level 1 is the mean of voxels 2i and 2i+1, so its centre is 2i + .5."""
        fine = np.zeros((200, 220, 280))
        fine[:] = 4+ramp(fine.shape, (1., 0, .125), 0.)
        half = fine.reshape(100, 2, 110, 2, 140, 2).mean((1, 3, 5))
        ink = ink_volume(self.at/'i', np.rint(half*1).astype('u1'), level='1')
        got, _ = self.look(ink, self.segment(*flat(z=80, rows=(20, 180), cols=(40, 240), gap=(20, 20))), '--voxels', 0)
        self.assertEqual(got.shape, (90, 110))                             # one pixel for one voxel of level 1
        want = 4+80+.125*(40+2*np.arange(100))
        self.assertLessEqual(abs(got[5, :100]-want).max(), 1.01)
        self.assertLess(abs((got[5, :100]-want).mean()), .15)              # without the half voxel the mean is off by a half
        again, _ = self.look(ink, self.segment(*flat(z=80, rows=(20, 180), cols=(40, 240), gap=(20, 20))), '--voxels', 0, '--factor', 2)
        np.testing.assert_array_equal(got, again)

    def test_a_level_without_a_number_needs_the_factor(self):
        ink = ink_volume(self.at/'i', np.full((100, 110, 140), 7, 'u1'), level='full')
        with self.assertRaisesRegex(SystemExit, '--factor'):
            self.look(ink, self.segment(*flat()))
        self.look(ink, self.segment(*flat()), '--factor', 1)

    def test_a_volume_cut_out_of_the_scan(self):
        a = np.rint(ramp()).astype('u1')
        want, _ = self.look(ink_volume(self.at/'i', a), self.segment(*flat(tilt=.2)))
        p, s = flat(tilt=.2)
        got, _ = self.look(self.at/'i', self.segment(p+np.array([3000, 200, 7000], 'f4'), s), '--origin', 7000, 200, 3000)
        np.testing.assert_array_equal(got, want)
        lost, said = self.look(self.at/'i', self.segment(p+np.array([3000, 200, 7000], 'f4'), s))
        self.assertTrue(set(np.unique(lost)) == {0, 1} and 'See also --factor and --origin' in said)

    def test_a_segment_that_leaves_the_volume(self):
        ink = ink_volume(self.at/'i', np.full((100, 110, 140), 90, 'u1'))
        got, said = self.look(ink, self.segment(*flat(cols=(-0+20, 220))))
        self.assertEqual(set(np.unique(got[:81, :120])), {90})             # x from 20 to 139
        self.assertEqual(set(np.unique(got[:81, 120:201])), {1})
        self.assertIn(f'{81*81/(81*201):.1%} outside the volume', said)
        self.assertIn(f'{81*120/(81*201):.1%} has scores ({81*120} of {81*201} pixels in rows 0 to 81, columns 0 to 120)', said)

    def test_depths_beyond_the_edge_do_not_pull_the_mean_down(self):
        got, _ = self.look(ink_volume(self.at/'i', np.full((100, 110, 140), 90, 'u1')), self.segment(*flat(z=1)))
        self.assertEqual(got[5, 5], 90)

    def test_the_scan_along_the_same_surface(self):
        a, b = np.rint(ramp()).astype('u1'), np.rint(ramp(by=(.5, 1, .1))).astype('u1')
        ink, seg = ink_volume(self.at/'i', a), self.segment(*flat(tilt=.3))
        package.put(self.at/'scan', b)
        self.look(ink, seg, '--scan', self.at/'scan', '--both')
        got, near = self.side('scan'), self.side('scan-near')
        want, _ = self.look(ink_volume(self.at/'k', b), seg, '--both')
        np.testing.assert_array_equal(got, want)
        np.testing.assert_array_equal(near, self.side('near'))
        package.put(self.at/'other', b[:-1])
        with self.assertRaisesRegex(SystemExit, 'not the scan that was read'):
            self.look(ink, seg, '--scan', self.at/'other')


class NotRead(Case):
    def test_outside_the_range_of_the_run(self):
        a = np.full((100, 110, 140), 90, 'u1')
        a[:, :, 70:] = 0
        got, said = self.look(ink_volume(self.at/'i', a, box=[0, 100, 0, 110, 0, 70]), self.segment(*flat()))
        self.assertEqual((set(np.unique(got[:81, :50])), set(np.unique(got[:81, 50:101]))), ({90}, {1}))
        self.assertIn(f'{51/101:.1%} outside the range of the run', said)

    def test_no_score_is_mixed_with_a_voxel_that_was_not_read(self):
        """Ink of 200 in every voxel that was read and 0 in all others: a place shows 200 or that it was not read, never something between."""
        read, a = np.zeros((176, 176, 176), bool), np.zeros((176, 176, 176), 'u1')
        read[20:150, 10:140, 30:170] = True
        read[88:, :88, :88] = False                                        # a run that was stopped: this tower has finished one layer, the others two
        a[read] = 200
        marks = {'0-0': 0, '0-1': 1, '1-0': 1, '1-1': 1}
        ink = look.Ink(ink_volume(self.at/'i', a, box=[20, 150, 10, 140, 30, 170], tower=1, marks=marks))
        rng = np.random.default_rng(0)
        q = np.concatenate([rng.uniform(5, 172, (40000, 3)), rng.uniform(86, 90, (40000, 3))])
        w = ink.why(q)
        self.assertGreater((w == 0).sum(), 20000)
        np.testing.assert_allclose(look.values(ink.scan, q[w == 0]), 200, atol=2.4)      # at most 1/256 along each of the three axes
        whole = np.argwhere(read)[::97]                                    # and no voxel that was read is lost
        self.assertFalse(ink.why(whole.astype(float)).any())
        for noise in (-.002, .002):                                        # not even with the rounding of 32-bit places
            self.assertFalse(ink.why(whole+noise).any())

    def test_a_picture_across_the_edge_of_the_range(self):
        """The same through the program: a slanted sheet leaves the range, and no pixel is darker than the ink."""
        a = np.zeros((100, 110, 140), 'u1')
        a[:60] = 200
        ink = ink_volume(self.at/'i', a, box=[0, 60, 0, 110, 0, 140])
        for more in ((), ('--voxels', 0), ('--largest',)):
            got, _ = self.look(ink, self.segment(*flat(z=30.3, tilt=.37)), *more)
            shown = got[:81, :101]
            self.assertEqual(set(np.unique(shown)), {1, 200}, more)

    def test_a_tower_that_is_not_finished(self):
        a = np.full((200, 110, 140), 90, 'u1')
        p, s = flat()
        p = p[..., [2, 1, 0]]                                              # rows along y, columns along z
        p[..., 2] += 60                                                    # z from 80 to 180
        p[..., 0] = 50
        seg = self.segment(p, s)
        got, said = self.look(ink_volume(self.at/'i', a, marks={'0-0': 0}, stored=lambda k: k[0] == 0), seg)
        self.assertEqual((set(np.unique(got[:81, :8])), set(np.unique(got[:81, 8:101]))), ({90}, {1}))
        self.assertIn(f'{93/101:.1%} not finished', said)
        for marks, note in (({}, False), ({'0-0': ''}, False), (None, True)):
            name = f'i{marks}{note}'.replace("'", '')
            ink = ink_volume(self.at/name, a, marks=marks, stored=lambda k: k[0] == 0)
            if marks == {}:
                (ink/'progress').mkdir()
            got, said = self.look(ink, seg)
            self.assertEqual(set(np.unique(got[:81, :8])), {90} if note else {1})
            self.assertEqual(set(np.unique(got[:81, 8:101])), {2} if note else {1})
            self.assertEqual('no folder "progress"' in said, note)

    def test_each_tower_has_its_own_mark(self):
        a = np.full((90, 90, 2400), 60, 'u1')
        p, s = flat(rows=(10, 60), cols=(2000, 2300))
        got, _ = self.look(ink_volume(self.at/'i', a, marks={'0-0': 1, '0-24': -1}), self.segment(p, s))
        self.assertEqual((set(np.unique(got[:51, :112])), set(np.unique(got[:51, 112:301]))), ({60}, {1}))      # 24 blocks end at x 2112

    def test_a_block_without_any_score_is_its_own_value(self):
        a = np.full((100, 110, 140), 90, 'u1')
        a[:, :, 88:] = 0
        a[:, :, 60:80] = 0
        got, said = self.look(ink_volume(self.at/'i', a), self.segment(*flat(z=30)))
        self.assertEqual((set(np.unique(got[:81, 41:59])), set(np.unique(got[:78, 69:101]))), ({3}, {2}))       # 0 in a block with scores; an empty block
        self.assertIn(f'{20*81/(81*101):.1%} is 0 in a block with scores (no ink, set aside or not read: the files cannot tell)', said)
        self.assertIn(f'{33/101:.1%} is in blocks without any score', said)

    def test_a_volume_without_run_json(self):
        ink = ink_volume(self.at/'i', np.full((100, 110, 140), 90, 'u1'))
        (ink/'run.json').unlink()
        got, said = self.look(ink, self.segment(*flat()))
        self.assertTrue(got[5, 5] == 90 and 'no run.json' in said)

    def test_the_real_runner_whole_ranged_and_inside(self):
        """The package itself, with its stand-in for the network, on example.py's volume: does look.py read the files it really writes?"""
        with contextlib.redirect_stdout(io.StringIO()):
            example.main(self.at/'example-8.640um.zarr')
            scan, seg = self.at/'example-8.640um.zarr', self.segment(example_segment.points(), (.1, .1))
            self.assertEqual(package.go(scan, self.at/'a'), 0)
            self.assertEqual(package.go(scan, self.at/'b', '--z0', 50, '--z1', 200), 0)
            big, _ = package.scan(self.at/'more')
            self.assertEqual(package.go(big, self.at/'c', '--z0', 50, '--z1', 400, '--inside'), 0)
        whole, _ = self.look(self.at/'a', seg, '--scan', scan)
        paper = self.side('scan')
        on = whole > 0
        # The segment lies on the sheet. t voxels off it the grey is 40+150 exp(-t^2/8) (example.py), so the mean over t = -3 to 3 is
        # 40+150*(1+2*(.8825+.6065+.3247))/7 = 40+150*4.627/7 = 139.2. Straight lines between voxels take off .7 (a twelfth of the mean second
        # derivative, 56.7/7/12), cutting to whole numbers .5, and the wave 10 sin(z/7) has the mean .2 over z = 4 to 254. Together 138.2.
        self.assertLess(abs(paper[on].mean()-138.2), 1)
        self.assertFalse((whole == 1).any() or (whole[on] < 4).any())
        part, _ = self.look(self.at/'b', seg)
        z = 4+np.arange(whole.shape[0])
        inner, outer = (z >= 53) & (z < 197), (z < 50) | (z >= 200)
        np.testing.assert_array_equal(part[inner], whole[inner])
        self.assertEqual(set(np.unique(part[outer])), {0, 1})
        # A flat sheet along z and y, z = row. Of the grid's crops in z only the one from 88 to 352 lies wholly within 50 to 400.
        p = np.stack(np.broadcast_arrays(200., np.arange(100, 301, 10), np.arange(0, 411, 10)[:, None]), -1).astype('f4')
        got, _ = self.look(self.at/'c', self.segment(p, (.1, .1)), '--voxels', 0)
        self.assertEqual(set(np.unique(got[:10, :150])), {0})              # a coordinate of 0 or less marks an invalid point, so up to z = 10 is no surface
        self.assertEqual((set(np.unique(got[11:88, :150])), set(np.unique(got[352:411, :150]))), ({1}, {1}))
        self.assertGreaterEqual(got[95:345, :150].min(), 3)


class AsAVisitor(Case):
    def test_the_commands_of_the_readme(self):
        """The commands under "Look at the ink on a segment", typed in a copy of the package. The ink comes from the stand-in. Packages that are not in
        requirements.lock end the program if anything asks for them."""
        home = self.at/'inkroute'
        shutil.copytree(HERE.parent, home, ignore=shutil.ignore_patterns('__pycache__', 'tests', 'venv', '*.zarr', '*.tifxyz', '*.tif', '*.pth', 'scans', 'out'))
        for name in ('scipy', 'tifffile', 'PIL'):
            (home/f'{name}.py').write_text('raise SystemExit("STOP: not installed")')
        section = (home/'README.md').read_text().split('## Look at the ink on a segment')[1].split('```')[1]
        lines = [q for q in section.splitlines() if q.startswith('python ')]
        self.assertEqual(len(lines), 2)
        with contextlib.redirect_stdout(io.StringIO()):
            example.main(home/'example-8.640um.zarr')
            self.assertEqual(package.go(home/'example-8.640um.zarr', home/'example-ink.zarr'), 0)
        for line in lines:
            done = subprocess.run([sys.executable, '-B', *line.split()[1:]], cwd=home, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn('SURFACE: ', done.stdout)
        for name in ('example-look.tif', 'example-look-scan.tif'):
            self.assertGreater(opened(home/name)[0].max(), 3)


if __name__ == '__main__':
    unittest.main()
