"""Independent exhaustive reference over all 512 three-by-three tiles."""
from collections import Counter, defaultdict
from itertools import product
from math import isclose

import numpy as np

from tomography import analyze


def scan(bits, direction):
    dx, dy = direction
    bins = Counter()
    for i, bit in enumerate(bits):
        y, x = divmod(i, 3)
        bins[dx*y - dy*x] += bit
    return tuple(bins[k] for k in range(min(bins), max(bins)+1))


def check():
    groups = defaultdict(list)
    for bits in product(range(2), repeat=9):
        groups[scan(bits,(1,0)), scan(bits,(0,1))].append(bits)
    for (rows, cols), tiles in groups.items():
        result = analyze(3, {(1,0):list(rows), (0,1):list(cols)})
        assert result['count'] == len(tiles)
        assert np.allclose(result['occupancy'], np.mean(tiles,axis=0).reshape(3,3))
        for w in result['witnesses']:
            assert tuple(np.ravel(w)) in tiles
        for choice in result['choices']:
            bucket = Counter(scan(tile,choice['direction']) for tile in tiles)
            expected = sum(k*k for k in bucket.values())/len(tiles)
            assert isclose(expected,choice['expected_remaining'])
            assert max(bucket.values()) == choice['worst_remaining']
    assert analyze(3,{(1,0):[3]*3,(0,1):[0]*3})['status']=='inconsistent'
    print(f'All 512 tiles across {len(groups)} measurement pairs verified.')


if __name__ == '__main__':
    check()
