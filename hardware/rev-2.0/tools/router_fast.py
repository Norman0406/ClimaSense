"""The search of router.py, compiled with numba.

`Router.find` spends nearly all of a routing run in its A* loop (about 15 us per node in
Python, a few million nodes per attempt). This is the same loop over the same grids, made
into machine code: same costs, same order of arithmetic, same heap key (f, cost, node), so
it returns the same path as the Python loop, node for node. The Python loop stays in
router.py; it runs when numba is missing, for searches with a goal function (the compiled
loop takes only a set of targets), and when CLIMASENSE_PY_ROUTER is set, which is how the
two are compared. The grid marking (mark_disc, mark_box) is compiled the same way.

numba goes into KiCad's own Python:
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -m pip install --user numba
The first run compiles the loop (a few seconds) and caches it in __pycache__.
"""

from __future__ import annotations

import heapq
import math

import numpy as np
from numba import njit

_SQRT2 = math.sqrt(2.0)
_H_DIAG = _SQRT2 - 2                       # the same constant router.py's heuristic uses
_DX = np.array([1, -1, 0, 0, 1, 1, -1, -1], dtype=np.int64)
_DY = np.array([0, 0, 1, -1, 1, -1, 1, -1], dtype=np.int64)
_DC = np.array([1.0, 1.0, 1.0, 1.0, _SQRT2, _SQRT2, _SQRT2, _SQRT2])


@njit(cache=True)
def _h(ix, iy, bx0, bx1, by0, by1, h_diag):
    dx = bx0 - ix if ix < bx0 else (ix - bx1 if ix > bx1 else 0)
    dy = by0 - iy if iy < by0 else (iy - by1 if iy > by1 else 0)
    return float(dx + dy) + h_diag * float(min(dx, dy))


@njit(cache=True)
def _search(g_top, g_bot, v_top, v_bot, net, n, nx, ny, src_nodes, src_costs, target,
            bx0, bx1, by0, by1, h_diag, allow_via, layer_ok, turn, bottom_cost, via_cost, limit,
            ddx, ddy, ddc):
    best = np.full(2 * n, 1e18)
    prev = np.full(2 * n, -1, dtype=np.int64)
    came = np.full(2 * n, -1, dtype=np.int8)
    heap = [(0.0, 0.0, 0.0)]
    heap.pop()
    for k in range(src_nodes.shape[0]):
        s = src_nodes[k]
        c = src_costs[k]
        best[s] = c
        idx = s % n
        heap.append((c + _h(idx % nx, idx // nx, bx0, bx1, by0, by1, h_diag), c, float(s)))
    heapq.heapify(heap)
    count = 0
    while len(heap) > 0:
        item = heapq.heappop(heap)
        cst = item[1]
        node = np.int64(item[2])
        if cst > best[node]:
            continue
        if target[node]:
            length = 1
            m = node
            while prev[m] >= 0:
                m = prev[m]
                length += 1
            path = np.empty(length, dtype=np.int64)
            m = node
            for k in range(length - 1, -1, -1):
                path[k] = m
                m = prev[m]
            return path
        count += 1
        if count > limit:
            return np.empty(0, dtype=np.int64)
        layer = node // n
        idx = node - layer * n
        iy = idx // nx
        ix = idx - iy * nx
        gl = g_top if layer == 0 else g_bot
        lc = 1.0 if layer == 0 else bottom_cost
        base = layer * n
        bend_from = came[node]
        for di in range(8):
            dx = ddx[di]
            dy = ddy[di]
            x = ix + dx
            y = iy + dy
            if x < 0 or y < 0 or x >= nx or y >= ny:
                continue
            j = y * nx + x
            v = gl[j]
            if v != 0 and v != net:
                continue
            if dx != 0 and dy != 0:
                v1 = gl[iy * nx + x]
                v2 = gl[y * nx + ix]
                if (v1 != 0 and v1 != net) or (v2 != 0 and v2 != net):
                    continue
            nc = cst + ddc[di] * lc + (turn[bend_from, di] if bend_from >= 0 else 0.0)
            nn = base + j
            if nc < best[nn]:
                best[nn] = nc
                prev[nn] = node
                came[nn] = di
                heapq.heappush(heap, (nc + _h(x, y, bx0, bx1, by0, by1, h_diag), nc, float(nn)))
        if allow_via:
            other = 1 - layer
            if layer_ok[other]:
                a = v_top[idx]
                b = v_bot[idx]
                if (a == 0 or a == net) and (b == 0 or b == net):
                    v = g_bot[idx] if other == 1 else g_top[idx]
                    if v == 0 or v == net:
                        nc = cst + via_cost
                        nn = other * n + idx
                        if nc < best[nn]:
                            best[nn] = nc
                            prev[nn] = node
                            came[nn] = -1                  # a via starts a new run
                            heapq.heappush(heap, (nc + _h(ix, iy, bx0, bx1, by0, by1, h_diag), nc, float(nn)))
    return np.empty(0, dtype=np.int64)


def find(router, net, sources, cls, targets, allow_via, limit, layers):
    """Router.find for a set of targets. Returns the list of nodes, or None."""
    n, nx = router.n, router.nx
    grid, gv = router.grid[cls], router.grid["via"]
    views = [np.frombuffer(g, dtype=np.int32) for g in (grid[0], grid[1], gv[0], gv[1])]
    tnodes = np.fromiter(targets, dtype=np.int64, count=len(targets))
    target = np.zeros(2 * n, dtype=np.bool_)
    target[tnodes] = True
    cells = tnodes % n
    cols, rows = cells % nx, cells // nx
    turn = getattr(router, "_turn_np", None)
    if turn is None:
        turn = router._turn_np = np.array(router.turn, dtype=np.float64)
    src_nodes = np.fromiter(sources.keys(), dtype=np.int64, count=len(sources))
    src_costs = np.fromiter(sources.values(), dtype=np.float64, count=len(sources))
    path = _search(views[0], views[1], views[2], views[3], net, n, nx, router.ny, src_nodes, src_costs,
                   target, int(cols.min()), int(cols.max()), int(rows.min()), int(rows.max()), _H_DIAG,
                   bool(allow_via), np.array([0 in layers, 1 in layers]), turn,
                   float(router.bottom_cost), float(router.via_cost), int(limit), _DX, _DY, _DC)
    return path.tolist() if path.shape[0] else None


@njit(cache=True)
def _mark_cells(g, ix0, iy0, odx, ody, nx, ny, owner):
    for k in range(odx.shape[0]):
        x = ix0 + odx[k]
        y = iy0 + ody[k]
        if 0 <= x < nx and 0 <= y < ny:
            i = y * nx + x
            cur = g[i]
            if cur == 0:
                g[i] = owner
            elif cur != owner:
                g[i] = -1


@njit(cache=True)
def _mark_box(g, ix0, ix1, iy0, iy1, nx, owner):
    for iy in range(iy0, iy1 + 1):
        base = iy * nx
        for i in range(base + ix0, base + ix1 + 1):
            cur = g[i]
            if cur == 0:
                g[i] = owner
            elif cur != owner:
                g[i] = -1


def mark_disc(g, ix0, iy0, offsets, nx, ny, owner):
    """Router._mark_disc on an array grid; `offsets` is a pair of int arrays (dx, dy)."""
    _mark_cells(np.frombuffer(g, dtype=np.int32), ix0, iy0, offsets[0], offsets[1], nx, ny, owner)


def mark_box(g, ix0, ix1, iy0, iy1, nx, owner):
    """Router._mark_rect's loop on an array grid, the cell range already clipped."""
    _mark_box(np.frombuffer(g, dtype=np.int32), ix0, ix1, iy0, iy1, nx, owner)


def offset_arrays(offsets):
    """A disc's cell offsets [(dx, dy), ...] as two int arrays, for mark_disc."""
    return (np.array([d[0] for d in offsets], dtype=np.int64), np.array([d[1] for d in offsets], dtype=np.int64))
