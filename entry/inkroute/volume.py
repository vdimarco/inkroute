"""The scan as blocks of a Zarr array, and the ink written as another one of the same shape."""
from collections import OrderedDict
import contextlib
import json
import os
from pathlib import Path
import re
import threading

import numcodecs
import numpy as np


class Unwritable(OSError):
    """The output could not be written: a full or failing disk, not a crop."""


class Lost(SystemExit):
    """The volume itself is gone while the program runs, for example an unmounted disk."""


class Missing(RuntimeError):
    pass


def remote(path):
    return '://' in str(path)


def opened(path):
    """The package reads a volume in a local folder. A network address is refused: the libraries for it are not in requirements.lock."""
    if remote(path):
        raise SystemExit(f'STOP: {path} is a network address. This program reads a volume in a local folder; copy the volume first.')
    return str(path)


class Scan:
    """One level of an OME-Zarr volume, 8 bits, axes z, y, x. Blocks are kept in memory up to `keep` bytes; safe to use from several threads."""
    def __init__(self, path, level='0', missing='fill', keep=6 << 30):
        import zarr
        if missing not in ('fill', 'error'):
            raise ValueError(missing)
        self.path, self.level, self.missing = str(path).rstrip('/'), str(level), missing
        self.array = zarr.open_array(opened(f'{self.path}/{self.level}'), mode='r')
        if self.array.ndim != 3 or self.array.dtype != np.uint8:
            raise SystemExit(f'STOP: expected a volume of 8 bits with three axes, found {self.array.dtype} {self.array.shape}')
        self.shape, self.chunks = self.array.shape, self.array.chunks
        self.most, self.kept, self.held, self.lock = keep, OrderedDict(), 0, threading.Lock()
        self.blocks_read, self.absent = 0, set()                         # blocks read; blocks not in the volume, taken as empty with --missing fill
        self.fill, self.shards = int(self.array.fill_value or 0), self.array.shards
        self.closed = self.closed_shards()
        if self.closed and (self.fill or missing == 'error'):
            raise SystemExit(f'STOP: {self.path}/{self.level} packs its blocks in shards in a way that this program cannot look into (another index table than '
                             'the usual one, shards inside shards, or shards packed once more). A block left out inside a shard would not be noticed'
                             +(f' and would be read as papyrus of the value {self.fill} (fill_value).' if self.fill else ', and --missing error asks for that.')
                             +' Store the volume in the usual way first.')

    def attributes(self):
        import zarr
        try:
            return dict(zarr.open_group(opened(self.path), mode='r').attrs)
        except FileNotFoundError:                                          # no group: no description; the name or --voxel-um then says
            return {}
        except Exception as e:
            raise SystemExit(f'STOP: the description of {self.path} cannot be read: {type(e).__name__}: {e}; the voxel size is not clear')

    def described(self):
        """Is the level's own description still on the disk? Without it a missing block would mean a lost volume, not an empty block."""
        root = Path(self.path)/self.level
        return (root/'.zarray').is_file() or (root/'zarr.json').is_file()

    def name(self, k):
        """The file that holds block k, or its shard, as the volume's own description names it. Zarr reads no other."""
        return self.array.metadata.encode_chunk_key(tuple(i*c//n for i, c, n in zip(k, self.chunks, self.shards)) if self.shards else tuple(k))

    def there(self, k):
        """Is this block on the local disk? In a closed shard nobody can tell; there only a shard that is lost as a whole is noticed."""
        f = Path(self.path)/self.level/self.name(k)
        return f.is_file() and (not self.shards or self.closed or self.in_shard(f, k))

    def closed_shards(self):
        """Are there shards that in_shard cannot look into?"""
        codecs = self.array.metadata.to_dict().get('codecs', ())           # Zarr 2 has no such list, and no shards
        how = codecs[0].get('configuration', {}) if codecs else {}
        table = how.get('index_codecs', ())
        usual = self.shards and [c['name'] for c in table] == ['bytes', 'crc32c'] and table[0].get('configuration', {}).get('endian') == 'little'
        return json.dumps(codecs, default=str).count('"sharding_indexed"') > bool(usual)

    def in_shard(self, f, k):
        """Is block k in this shard? The shard's own table says so: two numbers of 8 bytes a block, all bits set for one that was left out."""
        per = [n//c for n, c in zip(self.shards, self.chunks)]
        size = 16*int(np.prod(per))+4                                      # and a checksum of 4 bytes
        with open(f, 'rb') as g:
            g.seek(*((0, 0) if self.array.metadata.to_dict()['codecs'][0]['configuration']['index_location'] == 'start' else (-size, 2)))
            table = np.frombuffer(g.read(size-4), '<u8').reshape(*per, 2)
        return bool((table[tuple(i % n for i, n in zip(k, per))] != 2**64-1).any())

    def left_out(self, k):
        """Block k is not there. May it be taken as empty? Stops if its file lies under another name, or if Zarr would read something else than 0."""
        name, root = self.name(k), Path(self.path)/self.level
        i = re.findall(r'\d+', name)
        other = [n for n in ('/'.join(i), '.'.join(i), '/'.join(['c', *i]), '.'.join(['c', *i])) if n != name and (root/n).is_file()]
        if other and not (root/name).is_file():
            raise Lost(f'STOP: block {k} of {root} should be in the file {name}, by the volume\'s own description. That file is not there, but {other[0]} is. '
                       'Zarr does not read it, and the block would be taken as empty. Rename the files, or correct the description (dimension_separator in '
                       '.zarray, chunk_key_encoding in zarr.json). Then run the same command again.')
        if self.missing == 'error':
            raise Missing(f'Block {k} of {root} is not on this disk (file {name}). It is not taken as empty.')
        if self.fill:
            raise Lost(f'STOP: block {k} of {root} is not stored (file {name}), and the volume\'s description gives such a block the value {self.fill} '
                       f'(fill_value). Here only 0 is empty: {self.fill} would be read as papyrus. If the block was lost, complete the copy. If it is '
                       'empty, set fill_value to 0 in the copy\'s description. Then run the same command again.')

    def block(self, k):
        with self.lock:
            if k in self.kept:
                self.kept.move_to_end(k)
                return self.kept[k]
        if not self.there(k):
            if not self.described():
                raise Lost(f'STOP: {self.path}/{self.level} is gone: its own description is no longer there. The disk may have been unmounted or the '
                           'volume moved. Nothing more is read or written; put the volume back and run the same command again.')
            self.left_out(k)
            with self.lock:
                self.absent.add(k)
        a = np.asarray(self.array[tuple(slice(i*c, min((i+1)*c, n)) for i, c, n in zip(k, self.chunks, self.shape))])
        with self.lock:
            self.blocks_read += 1
            if k not in self.kept:
                self.kept[k] = a
                self.held += a.nbytes
                while self.held > self.most and len(self.kept) > 1:
                    self.held -= self.kept.popitem(last=False)[1].nbytes
        return a

    def crop(self, lo, size):
        """A cube of `size` voxels from corner lo; 0 beyond the edge of the volume."""
        out, lo = np.zeros((size,)*3, 'u1'), np.asarray(lo)
        a, e, c = np.maximum(lo, 0), np.minimum(lo+size, self.shape), np.array(self.chunks)
        if (e <= a).any():
            return out
        for d in np.ndindex(*((e-1)//c-a//c+1)):
            k = a//c+d
            s, t = np.maximum(a, k*c), np.minimum(e, (k+1)*c)
            b = self.block(tuple(int(i) for i in k))
            out[tuple(slice(int(i), int(j)) for i, j in zip(s-lo, t-lo))] = b[tuple(slice(int(i), int(j)) for i, j in zip(s-k*c, t-k*c))]
        return out


UNITS = {'micrometer': 1., 'micrometre': 1., 'nanometer': 1e-3, 'nanometre': 1e-3, 'millimeter': 1e3, 'millimetre': 1e3}
AGREE = 5e-4                                                               # micrometres: two sources of the pitch agree if they differ by less


class Pitch(SystemExit):
    pass


def described(scan):
    """The pitch in micrometres that the volume's own OME description gives for the selected level, None if it gives none, or a stop if what it
    gives is unclear, contradicts itself, or is not the same on all three axes. A scale without units is never taken as micrometres."""
    attrs = scan.attributes()
    nested = attrs.get('ome', {})
    if not isinstance(nested, dict):
        raise Pitch(f'STOP: the OME description of {scan.path} is malformed')
    if 'multiscales' in nested:
        if 'multiscales' in attrs:
            raise Pitch(f'STOP: {scan.path} has two sets of multiscales. Supply one unambiguous description.')
        attrs = nested
    if 'multiscales' not in attrs:
        return None
    where = f'the description of {scan.path}'
    m = attrs['multiscales']
    if not isinstance(m, list) or len(m) != 1 or not isinstance(m[0], dict):
        raise Pitch(f'STOP: {where} must hold one multiscale image; the voxel size is not clear')
    m = m[0]
    axes = m.get('axes')
    if not isinstance(axes, list) or [a.get('name') if isinstance(a, dict) else a for a in axes] != ['z', 'y', 'x'] \
            or any(isinstance(a, dict) and a.get('type', 'space') != 'space' for a in axes):
        raise Pitch(f'STOP: {where} must have the three spatial axes z, y, x in that order; the voxel size is not clear')
    units = {str(a.get('unit')).lower() if isinstance(a, dict) and a.get('unit') is not None else None for a in axes}
    if len(units) != 1 or not units <= set(UNITS) | {None}:
        raise Pitch(f'STOP: {where} gives the units {sorted(map(str, units))}; the voxel size is not clear')
    unit = units.pop()

    def scale(transforms, what):
        if transforms is None:
            return np.ones(3)
        kinds = [t.get('type') for t in transforms]
        if any(k not in ('scale', 'translation') for k in kinds) or kinds.count('scale') > 1:
            raise Pitch(f'STOP: {where}: {what} has transforms {kinds}; the voxel size is not clear')
        s = next((t.get('scale') for t in transforms if t.get('type') == 'scale'), [1, 1, 1])
        if not isinstance(s, list) or len(s) != 3 or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and np.isfinite(v) and v > 0 for v in s):
            raise Pitch(f'STOP: {where}: the scale of {what} is {s}; a voxel size needs three finite positive numbers')
        return np.array(s, float)
    data = [d for d in m.get('datasets', []) if str(d.get('path')) == scan.level]
    if len(data) != 1:
        raise Pitch(f'STOP: {where} lists level {scan.level} {len(data)} times; the voxel size is not clear')
    transforms = data[0].get('coordinateTransformations')
    if not isinstance(transforms, list) or not all(isinstance(t, dict) for t in transforms) or \
            sum(t.get('type') == 'scale' for t in transforms) != 1:
        raise Pitch(f'STOP: {where} must declare one scale at level {scan.level}')
    s = scale(transforms, f'level {scan.level}')*scale(m.get('coordinateTransformations'), 'the whole image')
    if unit is None:
        if scan.level == '0' and np.all(s == 1):
            return None                                                    # the organisers' volumes: level 0, factors 1 1 1, no unit; the name or --voxel-um says
        raise Pitch(f'STOP: {where} gives the scale {s.tolist()} without a unit at level {scan.level}; the voxel size is not clear')
    s = s*UNITS[unit]                                                      # micrometres first, then compared
    if np.ptp(s) > AGREE:
        raise Pitch(f'STOP: {where} gives unequal spacing {s.tolist()} um at level {scan.level}; this program needs one voxel size on all three axes')
    return float(s.max())                                                  # the largest, for the size guard


def named(scan):
    """The pitch in the volume's name (...-9.362um-...), for level 0 only: a name says nothing about a coarser level."""
    found = re.findall(r'-(\d+(?:\.\d+)?)um(?=-|\.|$)', Path(scan.path).name)
    if len(set(found)) > 1:
        raise Pitch(f'STOP: the name {Path(scan.path).name} gives two voxel sizes')
    return float(found[0]) if found and scan.level == '0' else None


def pitch(scan, given=None):
    """(micrometres, where it came from) for the selected level. Every source there is must agree: the description, the name (level 0 only) and the
    value given with --voxel-um. A given value never replaces a description or a name that says otherwise. Stops if no source says."""
    if given is not None and (isinstance(given, bool) or not np.isfinite(given) or given <= 0):
        raise Pitch(f'STOP: --voxel-um {given} is not a voxel size')
    said = {k: v for k, v in (('description', described(scan)), ('name', named(scan)), ('--voxel-um', None if given is None else float(given))) if v is not None}
    if not said:
        raise Pitch('STOP: the voxel size is not in the volume\'s description or name. Give it with --voxel-um.')
    if max(said.values())-min(said.values()) > AGREE:
        raise Pitch(f'STOP: the voxel size is not clear: {", ".join(f"{k} {v}" for k, v in said.items())}. They must agree.')
    return max(said.values()), '+'.join(said)                          # the largest of the sources that agree, for the size guard


def voxel_size(scan, given=None):
    """Micrometres for the selected level, as pitch() resolves them."""
    return pitch(scan, given)[0]




class Ink:
    """The output: OME-Zarr (Zarr 2), 8 bits, same shape and position as the scan's level. 0 no ink or not read, 255 ink. A block appears whole or not at all."""
    def __init__(self, path, shape, chunk, um, note):
        self.root, self.chunk, self.shape = Path(path), chunk, [int(n) for n in shape]
        self.codec = numcodecs.Blosc(cname='zstd', clevel=3, shuffle=numcodecs.Blosc.NOSHUFFLE)
        axes = [{'name': a, 'type': 'space', 'unit': 'micrometer'} for a in 'zyx']
        data = [{'path': '0', 'coordinateTransformations': [{'type': 'scale', 'scale': [um]*3}]}]
        self.put(self.root/'.zgroup', json.dumps({'zarr_format': 2}).encode())
        self.put(self.root/'.zattrs', json.dumps({'multiscales': [{'version': '0.4', 'name': 'ink', 'axes': axes, 'datasets': data}], 'ink': note}, indent=1).encode())
        self.put(self.root/'0'/'.zarray', json.dumps({'zarr_format': 2, 'shape': self.shape, 'chunks': [chunk]*3, 'dtype': '|u1', 'fill_value': 0, 'order': 'C', 'filters': None, 'dimension_separator': '/', 'compressor': self.codec.get_config()}, indent=1).encode())

    @staticmethod
    def put(path, data):
        """Write beside, flush to the disk, then rename: neither a stop nor a power cut leaves half a file. A failed write leaves no part behind."""
        part = path.with_name(f'.{path.name}.{os.getpid()}.{threading.get_ident()}.part')
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(part, 'wb') as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            os.replace(part, path)
        except OSError as e:
            with contextlib.suppress(OSError):                             # a disk that has just turned read-only: the first error is the one to tell
                part.unlink(missing_ok=True)
            raise Unwritable(e.errno, f'{path}: {e.strerror or e}') from e

    def block(self, k, a):
        """Block k. One without ink is not stored; the array reads as 0 there."""
        path = self.root/'0'/str(k[0])/str(k[1])/str(k[2])
        if a.any():
            self.put(path, self.codec.encode(np.ascontiguousarray(a)))
        elif path.exists():                                                # a block that held ink before a stop and holds none now
            try:
                path.unlink()
            except OSError as e:
                raise Unwritable(e.errno, f'{path}: {e.strerror or e}') from e
