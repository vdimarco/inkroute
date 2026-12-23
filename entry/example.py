"""A small made-up volume to try the program on, without any scroll data:   python example.py example-8.640um.zarr

It writes an OME-Zarr folder (Zarr 2) of 264 x 264 x 264 voxels, unsigned 8 bits, axes z, y, x, 8.64 um, stored as the organisers store their
volumes: one level "0", uncompressed blocks of 128. Inside a cylinder are rolled sheets of grey papyrus; outside it everything is 0, which the program
reads as "nothing known". There is no ink in it; it shows that the program runs, not that it reads."""
import argparse
import json
from pathlib import Path

import numpy as np

SIZE, BLOCK, UM = 264, 128, 8.64


def volume():
    z, y, x = np.indices((SIZE,)*3, sparse=True)
    r = np.hypot(y-SIZE/2, x-SIZE/2)
    turn = np.mod(r+np.arctan2(y-SIZE/2, x-SIZE/2)*16/(2*np.pi), 16)       # a spiral, one turn every 16 voxels
    sheet = np.exp(-(turn-8)**2/8)
    grey = 40+150*sheet+10*np.sin(z/7.)
    return np.where(r < 120, np.clip(grey, 1, 255), 0).astype('u1')


def main(folder):
    root = Path(folder)
    if root.exists():
        raise SystemExit(f'STOP: {root} exists')
    a = volume()
    (root/'0').mkdir(parents=True)
    (root/'.zgroup').write_text(json.dumps(dict(zarr_format=2)))
    axes = [dict(name=k, type='space', unit='micrometer') for k in 'zyx']
    (root/'.zattrs').write_text(json.dumps(dict(multiscales=[dict(version='0.4', axes=axes, datasets=[dict(path='0', coordinateTransformations=[dict(type='scale', scale=[UM]*3)])])])))
    (root/'0'/'.zarray').write_text(json.dumps(dict(zarr_format=2, shape=[SIZE]*3, chunks=[BLOCK]*3, dtype='|u1', fill_value=0, order='C', filters=None, dimension_separator='/', compressor=None)))
    for k in np.ndindex(*(-(-SIZE//BLOCK),)*3):
        part = np.zeros((BLOCK,)*3, 'u1')
        own = a[tuple(slice(i*BLOCK, i*BLOCK+BLOCK) for i in k)]
        part[tuple(slice(0, n) for n in own.shape)] = own
        f = root/'0'/'/'.join(map(str, k))
        f.parent.mkdir(parents=True, exist_ok=True)
        part.tofile(f)
    print(root, 'shape', a.shape, a.dtype, f'{UM} um', 'non-zero', f'{np.count_nonzero(a)/a.size:.1%}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('folder', help='the folder to write, for example example-8.640um.zarr; it must not exist yet')
    main(p.parse_args().folder)
