"""Point Blank (PS1/PS2) archive + LZ + TIM support.

Archive: u32 count, u32 offset[count] (relative to archive start), nested.
Leaf:    u32 unpacked_size, LZ stream.
LZ:      flag byte, LSB first; 1 = literal, 0 = u16le (distance << 5 | length-3),
         positions before the start of output read as zero.
"""
import struct
import numpy as np


def unlz(d, p):
    size, = struct.unpack_from("<I", d, p)
    if not 16 <= size <= 0x100000:
        return None
    p += 4
    out = bytearray()
    try:
        while len(out) < size:
            flags = d[p]
            p += 1
            for _ in range(8):
                if len(out) >= size:
                    break
                if flags & 1:
                    out.append(d[p])
                    p += 1
                else:
                    v = d[p] | d[p + 1] << 8
                    p += 2
                    dist = v >> 5
                    if dist == 0:
                        return None
                    for _ in range((v & 31) + 3):
                        s = len(out) - dist
                        out.append(out[s] if s >= 0 else 0)
                flags >>= 1
    except IndexError:
        return None
    return (bytes(out[:size]), p) if len(out) - size < 4 else None


def table(d, base, end):
    if base + 8 > end:
        return None
    n, = struct.unpack_from("<I", d, base)
    if not 1 <= n <= 4096 or base + 4 + 4 * n > end:
        return None
    offs = struct.unpack_from("<%dI" % n, d, base + 4)
    if offs[0] < 4 + 4 * n or offs[0] > 4 + 4 * n + 64:
        return None
    if any(b < a for a, b in zip(offs, offs[1:])) or base + offs[-1] > end:
        return None
    return offs


def leaves(d, base=0, end=None, path=()):
    """Yield (path, start, end) for every leaf of a nested archive."""
    end = len(d) if end is None else end
    t = table(d, base, end)
    if t is None:
        yield path, base, end
        return
    for i, o in enumerate(t):
        e = base + (t[i + 1] if i + 1 < len(t) else end - base)
        if e > base + o:
            yield from leaves(d, base + o, e, path + (i,))


def tim(b, pal=0):
    """Decode a TIM to an RGB array, or None."""
    if len(b) < 20 or b[:4] != b"\x10\0\0\0":
        return None
    f, = struct.unpack_from("<I", b, 4)
    if f & ~11:
        return None
    p, clut = 8, None
    if f & 8:
        n, _, _, w, h = struct.unpack_from("<IHHHH", b, p)
        if n < 12 or p + 12 + 2 * w * h > len(b):
            return None
        clut = np.frombuffer(b, "<u2", w * h, p + 12)
        p += n
    if p + 12 > len(b):
        return None
    n, _, _, w, h = struct.unpack_from("<IHHHH", b, p)
    if not w or not h or p + 12 + 2 * w * h > len(b):
        return None
    raw = np.frombuffer(b, np.uint8, 2 * w * h, p + 12).reshape(h, 2 * w)
    m = f & 3
    if m == 2:
        c = raw.copy().view("<u2")
    elif m < 2:
        if m == 0:
            raw = np.stack([raw & 15, raw >> 4], 2).reshape(h, 4 * w)
        size = 16 if m == 0 else 256
        if clut is None:
            g = raw * (17 if m == 0 else 1)
            return np.stack([g] * 3, 2).astype(np.uint8)
        c = np.resize(clut[pal * size:], size)[raw]
    else:
        return None
    c = c.astype(np.uint16)
    return np.stack([(c >> s & 31) << 3 for s in (0, 5, 10)], 2).astype(np.uint8)


def images(d):
    for path, s, e in leaves(d):
        r = unlz(d, s)
        b = r[0] if r else d[s:e]
        im = tim(b)
        if im is not None:
            yield path, s, im


def pack(b):
    """Smallest LZ stream unlz() can read: longest match per position, then a shortest-path choice (literal 9 bits, match 17)."""
    n = len(b)
    best = [0] * n
    dist = [0] * n
    seen = {}
    for i in range(n):
        key = b[i:i + 3]
        if len(key) == 3:
            l0 = 0
            chain = seen.setdefault(key, [])
            for k in reversed(chain):
                if i - k > 2047:
                    break
                if l0 and b[k + l0:k + l0 + 1] != b[i + l0:i + l0 + 1]:
                    continue
                m = 3
                while m < 34 and i + m < n and b[k + m] == b[i + m]:
                    m += 1
                if m > l0:
                    l0, dist[i] = m, i - k
                    if m == 34 or i + m == n:
                        break
            best[i] = l0
            chain.append(i)
    cost = [0] * (n + 1)
    step = [1] * n
    for i in range(n - 1, -1, -1):
        c, s = cost[i + 1] + 9, 1
        for m in range(3, best[i] + 1):
            if cost[i + m] + 17 < c:
                c, s = cost[i + m] + 17, m
        cost[i], step[i] = c, s
    out = bytearray(struct.pack("<I", n))
    i = 0
    while i < n:
        f, buf = 0, bytearray()
        for bit in range(8):
            if i >= n:
                break
            if step[i] == 1:
                f |= 1 << bit
                buf.append(b[i])
            else:
                buf += struct.pack("<H", dist[i] << 5 | step[i] - 3)
            i += step[i]
        out.append(f)
        out += buf
    return bytes(out)
