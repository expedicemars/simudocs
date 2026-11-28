import sys
sys.path.insert(0, sys.argv[1])
from svglib import *

s = Svg(1560, 1040)
HL = {"SCL": "#1098ad", "SDA": "#82c91e", "D13": "#e64980", "D12": "#8d5524", "D11": "#1d6fd6", "D4": "#8e44ad",
      "D3": "#e9c400", "D2": "#2b9348", "A3": "#f08c00", "5V": "#d62828", "3V3": "#f08c00"}

U = uno(s, 640, 580, w=700, h=380, highlight=HL)

R5, RG, R3 = 470, 495, 520   # lišty: 5 V, GND, 3,3 V
RX1 = 1460
s.wire([(20, R5), (RX1, R5)], C["red"], width=6)
s.wire([(40, RG), (RX1, RG)], C["black"], width=6)
s.wire([(60, R3), (RX1, R3)], C["orange"], width=6)
for y, t, c in ((R5, "5 V", C["red"]), (RG, "GND", C["black"]), (R3, "3,3 V", C["orange"])):
    s.text(RX1 + 12, y, t, size=14, fill=c, anchor="start", weight="bold")
# napájení lišt z Arduina
p = U["3V3"]; s.wire([p, (p[0], 990), (60, 990), (60, R3)], C["orange"])
p = U["5V"]; s.wire([p, (p[0], 1005), (20, 1005), (20, R5)], C["red"])
p = U["GND_b"]; s.wire([p, (p[0], 1020), (40, 1020), (40, RG)], C["black"])

PIN_Y = 300  # y pinů senzorů
H = 170


def sensor_box(x, w, fill, edge, title, sub, pins, title_col="#fff", pin_lab="#fff", deco=None):
    y = PIN_Y - H
    s.rect(x + 3, y + 4, w, H, "#000", rx=8, extra='fill-opacity="0.12"')
    s.rect(x, y, w, H, fill, stroke=edge, rx=8, sw=2)
    s.text(x + w / 2, y + 22, title, size=15, fill=title_col, weight="bold", layer="items")
    if sub:
        s.text(x + w / 2, y + 41, sub, size=11, fill=title_col, layer="items")
    if deco:
        deco(x, y + 55, w)
    out = {}
    n = len(pins)
    for i, name in enumerate(pins):
        px = x + w * (i + 0.5) / n
        out[name] = s.pin(px, PIN_Y, name, "bottom", size=11, lab_color=pin_lab)
    return out


def drop(p, rail_y, color, w=4):
    s.wire([p, (p[0], rail_y)], color, width=w)
    s.dot(p[0], rail_y, color, r=5)


def sig(p, level, tgt, color):
    s.wire([p, (p[0], level), (tgt[0], level), tgt], color, width=4)


# --- BMP280 (fialový, 3,3 V!) ---
B = sensor_box(60, 210, "#6f2dbd", "#3c1361", "BMP280", "tlak + teplota",
               ["VCC", "GND", "SCL", "SDA", "CSB", "SDO"],
               deco=lambda x, y, w: s.rect(x + w / 2 - 14, y, 28, 28, "#dee2e6", stroke="#868e96", rx=3))
drop(B["VCC"], R3, C["orange"]); drop(B["CSB"], R3, C["orange"])
drop(B["GND"], RG, C["black"]); drop(B["SDO"], RG, C["black"])
sig(B["SCL"], 430, U["SCL"], C["cyan"])
sig(B["SDA"], 445, U["SDA"], C["lime"])
s.label(165, 105, "napájení jen 3,3 V!", color="#6f2dbd", size=12)

# --- microSD modul ---
M = sensor_box(310, 240, "#1c4fb0", "#0b2b66", "microSD modul", "čtečka karty",
               ["GND", "VCC", "MISO", "MOSI", "SCK", "CS"],
               deco=lambda x, y, w: s.rect(x + 60, y, w - 120, 34, "#adb5bd", stroke="#495057", rx=3))
drop(M["GND"], RG, C["black"]); drop(M["VCC"], R5, C["red"])
sig(M["MISO"], 385, U["D12"], C["brown"])
sig(M["MOSI"], 400, U["D11"], C["blue"])
sig(M["SCK"], 415, U["D13"], C["pink"])
sig(M["CS"], 370, U["D4"], C["purple"])


def grill(x, y, w):
    for i in range(3):
        for j in range(4):
            s.rect(x + 22 + j * 32, y + i * 16, 22, 9, "#ced4da", rx=2)


# --- AM2302 (bílá krabička) ---
A = sensor_box(590, 170, "#f1f3f5", "#868e96", "AM2302", "(čip DHT22)", ["+", "DATA", "−"],
               title_col="#212529", pin_lab="#212529", deco=grill)
drop(A["+"], R5, C["red"]); drop(A["−"], RG, C["black"])
sig(A["DATA"], 340, U["D3"], C["yellow"])
# pull-up 10k mezi DATA a +
resistor_h(s, A["+"][0], A["DATA"][0], 322, "10 kΩ", body=36)
s.dot(A["+"][0], 322, C["red"], r=5); s.dot(A["DATA"][0], 322, C["yellow"], r=5)

# --- TLE4905L (Hallův senzor) ---
T = sensor_box(800, 170, "#c62828", "#7f1d1d", "TLE4905L", "Hallův senzor", ["VS", "GND", "Q"],
               deco=lambda x, y, w: s.rect(x + w / 2 - 18, y, 36, 26, "#212529", rx=4))
drop(T["VS"], R5, C["red"]); drop(T["GND"], RG, C["black"])
q = T["Q"]
d2 = U["D2"]
s.wire([q, (q[0], 325), (d2[0], 325), d2], C["green"], width=4)
s.wire([(d2[0], 325), (1250, 325)], C["green"], width=4)
s.dot(d2[0], 325, C["green"], r=5)
resistor_v(s, 1250, 325, R5, "10 kΩ", label_side="left")
s.dot(1250, R5, C["red"], r=5)

# --- fotorezistor + 10k ---
lx = 1400
s.rect(lx - 32, 150, 64, 64, "#f8f0e3", stroke="#b08968", rx=32, sw=2)
s.raw(f'<path d="M {lx - 18} 172 h 8 v 20 h 8 v -20 h 8 v 20 h 8" fill="none" stroke="#c0392b" stroke-width="3"/>')
s.text(lx, 118, "fotorezistor", size=13, fill="#212529", weight="bold", layer="items")
s.text(lx, 136, "PGM5549 / GL5549", size=11, fill="#495057", layer="items")
s.wire([(lx - 12, 214), (lx - 12, R5)], "#868e96", width=3)
s.dot(lx - 12, R5, C["red"], r=5)
s.wire([(lx + 12, 214), (lx + 12, 300)], "#868e96", width=3)
node = (lx + 12, 300)
resistor_v(s, node[0], 300, RG, "10 kΩ", label_side="right")
s.dot(node[0], RG, C["black"], r=5)
s.dot(node[0], 300, C["orange"], r=5)
a3 = U["A3"]
s.wire([node, (1530, 300), (1530, 980), (a3[0], 980), a3], C["orange"], width=4)
s.label(1490, 270, "do A3", color=C["orange"], size=12)

s.label(330, 545, "lišty napájení (jako okraj nepájivého pole)", color="#495057", size=12)

open(sys.argv[2], "w").write(svg_doc(s))
