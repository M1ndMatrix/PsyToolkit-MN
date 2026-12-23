"""Standalone SVG for displaying matched-pair group means, with no IDs."""
from html import escape
import math


def paired_svg(summary: dict, language: str = "en") -> str:
    labels = {
        "en": ("Matched group means", "Before", "After", "Matched pairs", "Observed change only"),
        "mn": ("Хос хэмжилтийн бүлгийн дундаж", "Өмнөх", "Дараах", "Бүрэн хос", "Зөвхөн ажиглагдсан өөрчлөлт"),
    }
    if language not in labels:
        raise ValueError("Language must be en or mn")
    title, before, after, pairs, note = map(escape, labels[language])
    n, a, b = summary["paired_n"], summary["before_mean"], summary["after_mean"]
    if not n or a is None or b is None:
        raise ValueError("At least one complete pair is required for a chart")
    if not all(math.isfinite(x) for x in (a, b)):
        raise ValueError("Chart requires finite means")
    # Start at zero for nonnegative values, include zero for negative values.
    lo, hi = min(0, a, b), max(0, a, b)
    if lo == hi:
        hi = 1
    extent = hi - lo
    if not math.isfinite(extent):
        raise ValueError("Chart range is too large")
    padding = extent * .12
    lo = lo - padding if lo < 0 else 0
    hi = hi + padding
    if not math.isfinite(hi - lo):
        raise ValueError("Chart range is too large")
    y = lambda v: 275 - (v - lo) / (hi - lo) * 182
    y0 = y(0)
    pieces = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 365" role="img" aria-labelledby="title desc">',
        f'<title id="title">{title}</title>',
        f'<desc id="desc">{before}: {a:.4g}; {after}: {b:.4g}; {pairs}: {n}. {note}.</desc>',
        '<rect width="640" height="365" rx="12" fill="#f8fafc"/>',
        '<g font-family="Arial, sans-serif" fill="#183247">',
        f'<text x="32" y="38" font-size="23" font-weight="bold">{title}</text>',
        f'<text x="32" y="65" font-size="15">{pairs}: {n}</text>',
    ]
    for tick in sorted(set([lo, 0, hi])):
        yt = y(tick)
        pieces.append(f'<line x1="88" y1="{yt:.2f}" x2="610" y2="{yt:.2f}" stroke="#c6d6de"/>')
        pieces.append(f'<text x="78" y="{yt+4:.2f}" text-anchor="end" font-size="12">{tick:.3g}</text>')
    for x, val, lab, fill in ((195, a, before, "#386fa4"), (400, b, after, "#13857d")):
        yy = y(val)
        pieces.append(f'<rect x="{x}" y="{min(yy,y0):.2f}" width="100" height="{abs(y0-yy):.2f}" fill="{fill}"/>')
        # Place labels inside chart bounds, above positive / below negative bars.
        label_y = max(89, yy - 8) if val >= 0 else min(290, yy + 16)
        pieces.append(f'<text x="{x+50}" y="{label_y:.2f}" text-anchor="middle" font-size="16" font-weight="bold">{val:.4g}</text>')
        pieces.append(f'<text x="{x+50}" y="313" text-anchor="middle" font-size="17">{lab}</text>')
    pieces.extend([f'<text x="320" y="345" text-anchor="middle" font-size="13">{note}.</text>', '</g></svg>'])
    return "\n".join(pieces)
