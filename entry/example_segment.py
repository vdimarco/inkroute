"""A made-up segment that fits the made-up volume of example.py, to try look.py on:     python example_segment.py example.tifxyz

It follows one turn of the rolled sheet, in the community's tifxyz format: x.tif, y.tif and z.tif hold the place of every grid point in voxels, meta.json
the number of grid points for one voxel. Rows run along the scroll (z), columns around it. One corner has no points, as in real segments."""
import argparse
import json
from pathlib import Path
import struct

import numpy as np

MIDDLE, TURN, RADIUS, SCALE = 132, 16, 88, .1                              # voxels; example.py's sheets lie at r + turn*angle/360 = 8, 24, 40, ...


def points(scale=SCALE):
    """Grid points, x, y, z, one for every 1/scale voxels."""
    z = np.arange(4, 262, 1/scale)
    angle = np.arange(0, 2*np.pi, 1/scale/RADIUS)
    r = RADIUS-TURN*angle/(2*np.pi)
    p = np.stack(np.broadcast_arrays(MIDDLE+r*np.cos(angle), MIDDLE+r*np.sin(angle), z[:, None]), -1).astype('f4')
    p[:3, :4] = -1                                                         # the mark for "no point here"
    return p


def write(folder, p, scale):
    """p: rows, columns, x y z. scale: grid points for one voxel, across and down."""
    folder = Path(folder)
    folder.mkdir(parents=True)
    for a, name in enumerate('xyz'):
        body = p[..., a].astype('<f4').tobytes()
        tags = [(256, p.shape[1]), (257, p.shape[0]), (258, 32), (259, 1), (262, 1), (273, 8), (277, 1), (278, p.shape[0]), (279, len(body)), (339, 3)]
        (folder/f'{name}.tif').write_bytes(struct.pack('<2sHI', b'II', 42, 8+len(body))+body+struct.pack('<H', len(tags))
                                           + b''.join(struct.pack('<HHII', t, 4 if t in (256, 257, 273, 278, 279) else 3, 1, v) for t, v in tags)+bytes(4))
    (folder/'meta.json').write_text(json.dumps(dict(format='tifxyz', type='seg', uuid=folder.name, scale=list(scale))))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('folder', help='the folder to write, for example example.tifxyz; it must not exist yet')
    folder = p.parse_args().folder
    if Path(folder).exists():
        raise SystemExit(f'STOP: {folder} exists')
    write(folder, points(), (SCALE, SCALE))
    print(folder, 'grid', points().shape[:2])
