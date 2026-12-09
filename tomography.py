"""Exact active discrete tomography for 3–5 pixel binary tiles."""
from itertools import product
from math import atan2, degrees, gcd, prod

import numpy as np


def offsets(n, direction):
    dx, dy = direction
    y, x = np.indices((n, n))
    intercept = dx * y - dy * x
    return intercept - intercept.min()


def directions(n):
    return [(dx, dy) for dx in range(n) for dy in range(1-n, n)
            if (dx > 0 or dy == 1) and gcd(dx, abs(dy)) == 1]


def project(grids, direction):
    """Exact integer line sums with lattice lines indexed by dx*y - dy*x."""
    n = grids.shape[-1]
    idx = offsets(n, direction).ravel()
    flat = grids.reshape(-1, n*n)
    result = np.zeros((len(flat), int(idx.max())+1), dtype=np.uint8)
    for i, detector in enumerate(idx):
        result[:, detector] += flat[:, i]
    return result


def survivors(n, observations):
    """Enumerate row-compatible grids before filtering remaining line sums."""
    if (1, 0) not in observations or (0, 1) not in observations:
        raise ValueError('Provide horizontal and vertical measurements.')
    if not 3 <= n <= 5:
        raise ValueError('Grid size must be 3, 4 or 5.')
    for d, values in observations.items():
        if d not in directions(n) or len(values) != int(offsets(n, d).max())+1:
            raise ValueError('Invalid direction or detector length.')
        if any(type(v) is not int or not 0 <= v <= n for v in values):
            raise ValueError('Line sums must be integers between zero and the grid size.')
    rows = np.array(list(product((0, 1), repeat=n)), dtype=np.uint8)
    row_counts = observations[(1, 0)]
    choices = [rows[rows.sum(axis=1) == k] for k in row_counts]
    # At most 10^5 row-compatible grids for n <= 5.
    ids = np.indices([len(c) for c in choices], dtype=np.int32).reshape(n, -1)
    candidates = np.stack([c[i] for c, i in zip(choices, ids)], axis=1)
    tested = prod(map(len, choices))
    for d, values in observations.items():
        if d != (1, 0) and len(candidates):
            candidates = candidates[np.all(project(candidates, d) == values, axis=1)]
    return candidates, tested


def analyze(n, observations):
    grids, tested = survivors(n, observations)
    if not len(grids):
        return {'count': 0, 'row_compatible': tested, 'status': 'inconsistent'}
    # Long oblique lattice vectors approach a pixel-by-pixel readout. Limit the
    # acquisition hardware to short directions and a coarse detector budget.
    menu = [d for d in directions(n) if max(map(abs, d)) <= 2]
    scores = []
    for d in menu:
        if d in observations:
            continue
        signals = project(grids, d)
        _, sizes = np.unique(signals, axis=0, return_counts=True)
        scores.append({'direction': list(d), 'angle': round(degrees(atan2(d[1], d[0])), 1),
                       'expected_remaining': float(sizes @ sizes / len(grids)),
                       'worst_remaining': int(sizes.max()), 'outcomes': len(sizes)})
    scores.sort(key=lambda s: (s['expected_remaining'], s['worst_remaining'], abs(s['angle'])))
    # A maximally different pair from one deterministic witness.
    a = grids[0]
    b = grids[np.argmax((a != grids).sum(axis=(1, 2)))]
    return {'status': 'unique' if len(grids)==1 else 'ambiguous',
            'count': len(grids), 'row_compatible': tested,
            'occupancy': grids.mean(axis=0).tolist(), 'witnesses': [a.tolist(), b.tolist()],
            'differing_cells': int((a != b).sum()), 'choices': scores}


def solve(request):
    n = request['size']
    if type(n) is not int or n not in (3, 4, 5):
        raise ValueError('size must be 3, 4 or 5')
    observations = {}
    for scan in request['scans']:
        d = tuple(scan['direction'])
        if len(d) != 2 or any(type(i) is not int for i in d) or d in observations:
            raise ValueError('Each scan needs a distinct integer direction.')
        observations[d] = scan['bins']
    return analyze(n, observations)
