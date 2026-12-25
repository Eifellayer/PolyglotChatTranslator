"""Fork: draws the round shapes of the program's own look (bubbles, buttons, switches) as PNG data.

Tk draws no soft edges by itself, so every shape is computed here from its distance to the outline and
handed to Tk as an image with transparency. Pure Python on purpose: no image library in the program.
"""
from __future__ import annotations

import math
import struct
import zlib


def rgb(color: str) -> tuple[int, int, int]:
    return int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)


def mix(first: str, second: str, share: float) -> str:
    """The color between two others; share 0 is the first, 1 the second."""
    return "#%02x%02x%02x" % tuple(round(a + (b - a) * share) for a, b in zip(rgb(first), rgb(second)))


def _chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def png(width: int, height: int, rows) -> bytes:
    """rows: one bytes object of width * 4 (red, green, blue, alpha) per line."""
    raw = b"".join(b"\0" + bytes(row) for row in rows)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
            + _chunk(b"IDAT", zlib.compress(raw, 1)) + _chunk(b"IEND", b""))


def read_png(data: bytes) -> tuple[int, int, bytes]:
    """Reads a file that png() wrote (8 bit RGBA, unfiltered lines): width, height, pixels."""
    width, height = struct.unpack(">II", data[16:24])
    packed, at = b"", 8
    while at < len(data):
        size = struct.unpack(">I", data[at:at + 4])[0]
        if data[at + 4:at + 8] == b"IDAT":
            packed += data[at + 8:at + 8 + size]
        at += size + 12
    raw, line = zlib.decompress(packed), width * 4 + 1
    return width, height, b"".join(raw[y * line + 1:(y + 1) * line] for y in range(height))


def shrink(data: bytes, size: int) -> bytes:
    """A square picture written by png(), reduced to size x size (area average, soft edges)."""
    width, _height, pixels = read_png(data)
    if size >= width:
        return data
    step, rows = width / size, []
    for y in range(size):
        row = bytearray()
        ys = range(int(y * step), max(int(y * step) + 1, int((y + 1) * step)))
        for x in range(size):
            total = [0, 0, 0, 0]
            xs = range(int(x * step), max(int(x * step) + 1, int((x + 1) * step)))
            for sy in ys:
                for sx in xs:
                    at = (sy * width + sx) * 4
                    alpha = pixels[at + 3]
                    total[0] += pixels[at] * alpha
                    total[1] += pixels[at + 1] * alpha
                    total[2] += pixels[at + 2] * alpha
                    total[3] += alpha
            alpha = total[3]
            row += bytes((total[0] // alpha, total[1] // alpha, total[2] // alpha,
                          alpha // (len(ys) * len(xs)))) if alpha else b"\0\0\0\0"
        rows.append(row)
    return png(size, size, rows)


def _cover(distance: float) -> float:
    """How much of a pixel lies inside, from the distance of its middle to the outline (inside: negative)."""
    return min(1.0, max(0.0, 0.5 - distance))


def layers(width: int, height: int, parts) -> bytes:
    """Small drawing: parts are (distance function, color), painted one over the other."""
    parts = [(distance, rgb(color)) for distance, color in parts]
    rows = []
    for y in range(height):
        row = bytearray()
        for x in range(width):
            red = green = blue = alpha = 0.0
            for distance, color in parts:
                share = _cover(distance(x + 0.5, y + 0.5))
                if share:
                    red, green, blue = (old * (1 - share) + new * share for old, new in zip((red, green, blue), color))
                    alpha += (1 - alpha) * share
            row += bytes((round(red / alpha), round(green / alpha), round(blue / alpha), round(alpha * 255))) \
                if alpha > 0.002 else b"\0\0\0\0"
        rows.append(row)
    return png(width, height, rows)


def boxes(width: int, height: int, parts) -> bytes:
    """The same for boxes only: parts are (left, top, right, bottom, radius, color). Only their rims are
    computed pixel by pixel, which is many times faster for a larger picture."""
    rows = [bytearray(4 * width) for _ in range(height)]
    for left, top, right, bottom, radius, color in parts:
        distance, color = box(left, top, right, bottom, radius), rgb(color)
        first, last = max(0, math.floor(left)), min(width, math.ceil(right))
        solid = bytes((*color, 255))
        for y in range(max(0, math.floor(top)), min(height, math.ceil(bottom))):
            row = rows[y]
            from_x, to_x = max(first, math.ceil(left + radius + 1)), min(last, math.floor(right - radius - 1))
            if to_x <= from_x or distance((from_x + to_x) / 2, y + 0.5) > -0.5:
                from_x = to_x = last                      # the upper and lower rim: every pixel
            row[4 * from_x:4 * to_x] = solid * (to_x - from_x)
            for x in (*range(first, from_x), *range(to_x, last)):
                share = _cover(distance(x + 0.5, y + 0.5))
                if share:
                    at = 4 * x
                    under = row[at + 3] / 255
                    alpha = under + (1 - under) * share
                    if share == 1 or not under:
                        row[at:at + 3] = bytes(color)
                    else:
                        row[at:at + 3] = bytes(round((old * under * (1 - share) + new * share) / alpha)
                                               for old, new in zip(row[at:at + 3], color))
                    row[at + 3] = round(255 * alpha)
    return png(width, height, rows)


# ---- distance functions for layers() -------------------------------------------------------
def disc(cx: float, cy: float, radius: float):
    return lambda x, y: math.hypot(x - cx, y - cy) - radius


def box(left: float, top: float, right: float, bottom: float, radius: float = 0.0):
    cx, cy, hx, hy = (left + right) / 2, (top + bottom) / 2, (right - left) / 2 - radius, (bottom - top) / 2 - radius

    def distance(x, y):
        dx, dy = abs(x - cx) - hx, abs(y - cy) - hy
        return math.hypot(max(dx, 0), max(dy, 0)) + min(max(dx, dy), 0) - radius
    return distance


def stroke(x1: float, y1: float, x2: float, y2: float, width: float):
    length = (x2 - x1) ** 2 + (y2 - y1) ** 2

    def distance(x, y):
        t = min(1.0, max(0.0, ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / length))
        return math.hypot(x - x1 - t * (x2 - x1), y - y1 - t * (y2 - y1)) - width / 2
    return distance


def down(cx: float, top: float, half: float, height: float):
    """A triangle that points down."""
    slope = math.hypot(half, height)
    return lambda x, y: max(top - y, (abs(x - cx) * height + (y - top) * half - half * height) / slope)


# ---- large round area: only the corners are computed ---------------------------------------
def rounded(width: int, height: int, radius: int, top: str, bottom: str = "", border: str = "",
            line: int = 0, ring: str = "", ring_width: int = 0, ground: str = "") -> bytes:
    """A filled area with round corners. bottom: color at the lower edge (gradient), border/line: outline
    inside the area, ring: a gap in the background's color around it, so overlapping bubbles stay apart.
    ground: the color behind the corners; the picture is then opaque, which Windows draws much faster."""
    radius = min(radius, width // 2, height // 2)
    first, last = rgb(top), rgb(bottom or top)
    edge = rgb(border) if border else None
    gap = rgb(ring) if ring else None
    behind = rgb(ground) if ground else None
    full_w, corner = width + 2 * ring_width, radius + ring_width
    full_h = height + 2 * ring_width
    outline = box(ring_width, ring_width, ring_width + width, ring_width + height, radius)
    rows = []
    for y in range(full_h):
        share = min(1.0, max(0.0, (y - ring_width) / max(1, height - 1)))
        fill = tuple(round(a + (b - a) * share) for a, b in zip(first, last))

        def pixel(x):
            distance = outline(x + 0.5, y + 0.5)
            color, alpha = fill, _cover(distance)
            if edge and line:
                inner = _cover(distance + line)
                color = tuple(round(e * (1 - inner) + f * inner) for e, f in zip(edge, fill))
            if gap and ring_width:
                outer = _cover(distance - ring_width)
                color = tuple(round(g * (1 - alpha) + c * alpha) for g, c in zip(gap, color))
                alpha = max(alpha, outer)
            if behind:
                return bytes((*(round(g * (1 - alpha) + c * alpha) for g, c in zip(behind, color)), 255))
            return bytes((*color, round(alpha * 255))) if alpha else b"\0\0\0\0"

        left = [pixel(x) for x in range(corner)]
        middle = pixel(full_w // 2) * (full_w - 2 * corner)
        rows.append(b"".join(left) + middle + b"".join(reversed(left)))
    return png(full_w, full_h, rows)
