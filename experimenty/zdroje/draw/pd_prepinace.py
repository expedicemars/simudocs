"""Obrázek přepínačů modulu USB-C PD (CH224K) s tabulkou napětí.  python3 pd_prepinace.py out.svg"""
import sys

rows = [("5 V", "OFF", "–", "–"), ("9 V", "ON", "ON", "ON"), ("12 V", "ON", "ON", "OFF"),
        ("15 V", "ON", "OFF", "OFF"), ("20 V", "ON", "OFF", "ON")]
W, H = 760, 330
s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
     'font-family="DejaVu Sans, sans-serif">', '<rect width="100%" height="100%" fill="#fff"/>']
x0, y0 = 30, 40
s.append(f'<rect x="{x0}" y="{y0}" width="300" height="230" rx="10" fill="#e5383b" stroke="#a4161a" stroke-width="3"/>')
s.append(f'<text x="{x0 + 40}" y="{y0 + 42}" font-size="30" font-weight="bold" fill="#fff">ON</text>')
s.append(f'<path d="M{x0 + 110} {y0 + 30} l0 -14 m-8 8 l8 -8 l8 8" stroke="#fff" stroke-width="3" fill="none"/>')
for i, on in enumerate([True, True, False]):  # nastavení 12 V
    cx = x0 + 60 + i * 90
    s.append(f'<rect x="{cx - 22}" y="{y0 + 60}" width="44" height="110" rx="6" fill="#f8f9fa" stroke="#6c757d" stroke-width="2"/>')
    ky = y0 + 66 if on else y0 + 118
    s.append(f'<rect x="{cx - 18}" y="{ky}" width="36" height="46" rx="5" fill="#343a40"/>')
    s.append(f'<text x="{cx}" y="{y0 + 208}" font-size="30" font-weight="bold" fill="#fff" text-anchor="middle">{i + 1}</text>')
s.append(f'<text x="{x0 + 150}" y="{y0 + 262}" font-size="20" font-weight="bold" fill="#212529" '
         'text-anchor="middle">Nastavení 12 V: 1 a 2 ON, 3 OFF</text>')
tx, ty, rh = 380, 40, 38
cw = [90, 80, 80, 80]


def cell(x, y, w, t, bold=False, fill="#fff"):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{rh}" fill="{fill}" stroke="#adb5bd"/>')
    b = ' font-weight="bold"' if bold else ""
    s.append(f'<text x="{x + w / 2}" y="{y + 26}" font-size="19" text-anchor="middle" fill="#212529"{b}>{t}</text>')


x = tx
for w, t in zip(cw, ["Napětí", "1", "2", "3"]):
    cell(x, ty, w, t, True, "#dee2e6")
    x += w
for r, row in enumerate(rows, 1):
    x, hl = tx, row[0] == "12 V"
    for w, t in zip(cw, row):
        cell(x, ty + r * rh, w, t, hl, "#ffe8a1" if hl else "#fff")
        x += w
s.append(f'<text x="{tx + 165}" y="{ty + 6 * rh + 30}" font-size="15" fill="#495057" '
         'text-anchor="middle">ON = páčka na straně s nápisem ON</text>')
s.append("</svg>")
open(sys.argv[1], "w").write("\n".join(s))
