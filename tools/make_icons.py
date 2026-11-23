#!/usr/bin/env python3
"""يولّد أيقونات PNG للتطبيق (192 و512) بمكتبة بايثون القياسية فقط.

الاستخدام:
    python3 tools/make_icons.py
"""

from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS_DIR = ROOT / "assets" / "icons"

TOP_COLOR = (18, 133, 123)  # #12857b
BOTTOM_COLOR = (11, 91, 85)  # #0b5b55
GLYPH_COLOR = (242, 251, 248)  # #f2fbf8

# إحداثيات الشعار داخل مربع 32×32 (مطابقة لـ favicon.svg)
STROKES = (
    ((7.0, 12.5), (25.0, 12.5)),
    ((9.5, 18.0), (22.5, 18.0)),
    ((13.0, 23.5), (19.0, 23.5)),
)
STROKE_WIDTH = 2.4
DOT_CENTER = (16.0, 6.6)
DOT_RADIUS = 1.9
CORNER_RADIUS = 8.0


def _distance_to_segment(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    length_sq = dx * dx + dy * dy
    if length_sq == 0:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / length_sq
    t = max(0.0, min(1.0, t))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _rounded_square_contains(x, y, size, radius):
    """x, y داخل مربع بالبكسل، وradius بالبكسل."""
    cx = min(max(x, radius), size - radius)
    cy = min(max(y, radius), size - radius)
    return (x - cx) ** 2 + (y - cy) ** 2 <= radius * radius


def render(size: int) -> bytes:
    scale = size / 32.0
    supersample = 3 if size <= 192 else 2
    radius = CORNER_RADIUS * scale
    stroke_w = STROKE_WIDTH * scale
    dot_r = DOT_RADIUS * scale
    dot_x, dot_y = DOT_CENTER[0] * scale, DOT_CENTER[1] * scale

    rows = []
    for py in range(size):
        row = bytearray()
        row.append(0)  # filter type
        for px in range(size):
            bg_hits = 0
            glyph_hits = 0
            samples = supersample * supersample
            for sy in range(supersample):
                for sx in range(supersample):
                    x = px + (sx + 0.5) / supersample
                    y = py + (sy + 0.5) / supersample
                    if not _rounded_square_contains(x, y, size, radius):
                        continue
                    bg_hits += 1
                    if (x - dot_x) ** 2 + (y - dot_y) ** 2 <= dot_r * dot_r:
                        glyph_hits += 1
                        continue
                    for (ax, ay), (bx, by) in STROKES:
                        if _distance_to_segment(
                            x, y, ax * scale, ay * scale, bx * scale, by * scale
                        ) <= stroke_w / 2:
                            glyph_hits += 1
                            break

            if bg_hits == 0:
                row.extend((0, 0, 0, 0))
                continue

            bg_alpha = bg_hits / samples
            glyph_alpha = glyph_hits / samples

            t = (py + 0.5) / size
            base = tuple(
                round(TOP_COLOR[i] + (BOTTOM_COLOR[i] - TOP_COLOR[i]) * t) for i in range(3)
            )
            color = tuple(
                round(base[i] * (1 - glyph_alpha) + GLYPH_COLOR[i] * glyph_alpha) for i in range(3)
            )
            row.extend((color[0], color[1], color[2], round(255 * bg_alpha)))
        rows.append(bytes(row))

    raw = b"".join(rows)
    compressed = zlib.compress(raw, 9)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    header = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", compressed)
        + chunk(b"IEND", b"")
    )


def main() -> None:
    ICONS_DIR.mkdir(parents=True, exist_ok=True)
    for size in (192, 512):
        target = ICONS_DIR / f"icon-{size}.png"
        target.write_bytes(render(size))
        print(f"كُتبت {target.relative_to(ROOT)} ({target.stat().st_size} بايت)")


if __name__ == "__main__":
    main()
