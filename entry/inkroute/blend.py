"""Simple blending of overlapping crops: a weighted mean with fixed triangular weights.

Everything is added as whole numbers, so the result does not depend on the order of the crops: a run that was stopped and went on, or was split over
several cards, gives the same bytes as one in a single go."""
from collections import OrderedDict
import threading

import numpy as np

ONE = 1 << 20                                                              # the whole number that stands for a weight times an answer of 1
LEAST = ONE >> 10                                                          # voxels with less weight than this in all stay 0


def triangle(edge):
    """Weight of every voxel of a crop, 1 in the middle and nearly 0 at the rim, as float32."""
    w = np.clip(1-np.abs(np.arange(edge, dtype='f4')-(edge-1)/2)/(edge/2), 0, None).astype('f4')
    return w[:, None, None]*w[None, :, None]*w[None, None, :]


def corners(grids, shape, edge, box, inside=False):
    """Sorted corners of all crops on the given grids that hold a voxel of box (z0, z1, y0, y1, x0, x1). inside: only crops that lie wholly in the box.
    A crop may reach past the far end of the volume, where it is empty."""
    out = set()
    for g in grids:
        axes = []
        for i in range(3):
            o, s, lo, hi = int(g['origin'][i]), int(g['step'][i]), box[2*i], box[2*i+1]
            if s < 1 or o < 0:
                raise ValueError(f'Not a grid: {g}')
            at = np.arange(o, shape[i], s)
            axes.append(at[(at >= lo) & (at+edge <= hi)] if inside else at[(at < hi) & (at+edge > lo)])
        out.update((int(z), int(y), int(x)) for z in axes[0] for y in axes[1] for x in axes[2])
    return sorted(out)


def fits(grids, shape, edge, box):
    """Is there a crop on the grids that lies wholly in the box?"""
    return any(all(((at := np.arange(int(g['origin'][i]), shape[i], int(g['step'][i]))) >= box[2*i])[at+edge <= box[2*i+1]].any() for i in range(3))
               for g in grids)


def touched(corner, edge, chunk):
    """Blocks of the output that a crop reaches."""
    a = [range(c//chunk, (c+edge-1)//chunk+1) for c in corner]
    return [(i, j, k) for i in a[0] for j in a[1] for k in a[2]]


class Blocks:
    """Sums of the blocks that still wait for crops. `wanted(k)` says which blocks are written at all."""
    def __init__(self, crops, edge, chunk, wanted):
        self.edge, self.chunk, self.left, self.sums, self.by = edge, chunk, {}, {}, {}
        for c in crops:
            for k in touched(c, edge, chunk):
                if wanted(k):
                    self.left[k] = self.left.get(k, 0)+1
        self.weight = whole(edge)
        self.mass, self.lock = OrderedDict(), threading.Lock()

    def cut(self, corner, k):
        """Where crop and block meet: slices in the crop, slices in the block."""
        a, b = [], []
        for c, i in zip(corner, k):
            lo, hi = max(c, i*self.chunk), min(c+self.edge, (i+1)*self.chunk)
            a.append(slice(lo-c, hi-c))
            b.append(slice(lo-i*self.chunk, hi-i*self.chunk))
        return tuple(a), tuple(b)

    def add(self, corner, part):
        """part: whole numbers, weight times answer, or None for a crop that gave no answer and so has no weight. Returns the blocks now complete."""
        done = []
        for k in touched(corner, self.edge, self.chunk):
            if k not in self.left:
                continue
            if part is not None:
                if k not in self.sums:
                    self.sums[k], self.by[k] = np.zeros((self.chunk,)*3, 'u4'), []
                a, b = self.cut(corner, k)
                self.sums[k][b] += part[a]
                self.by[k].append(tuple(c-i*self.chunk for c, i in zip(corner, k)))
            self.left[k] -= 1
            if not self.left[k]:
                del self.left[k]
                done.append((k, self.sums.pop(k, None), tuple(sorted(self.by.pop(k, ())))))
        return done

    def masses(self, offsets):
        """Sum of the weights over a block for crops at these offsets. Inside a scroll it is nearly always the same one."""
        with self.lock:
            if offsets in self.mass:
                self.mass.move_to_end(offsets)
                return self.mass[offsets]
        m = np.zeros((self.chunk,)*3, 'u4')
        for o in offsets:
            a, b = self.cut(o, (0, 0, 0))
            m[b] += self.weight[a]
        with self.lock:
            self.mass[offsets] = m
            while len(self.mass) > 32:
                self.mass.popitem(last=False)
        return m

    def value(self, total, offsets):
        """The weighted mean as 8 bits."""
        if total is None:
            return np.zeros((self.chunk,)*3, 'u1')
        m = self.masses(offsets)
        v = total/np.maximum(m, 1).astype('f8')
        return np.where(m >= LEAST, np.floor(np.clip(v, 0, 1)*255+.5), 0).astype('u1')


def whole(edge):
    """The weights as whole numbers, ONE in the middle. Answers are multiplied by these, and the same numbers are summed as the weight of a voxel."""
    return np.rint(triangle(edge).astype('f8')*ONE).astype('u4')
