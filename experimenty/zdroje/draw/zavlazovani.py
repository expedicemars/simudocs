import sys
sys.path.insert(0, sys.argv[1])
from svglib import *

W, Hh = 1720, 1220
s = Svg(W, Hh)
HL = {"D3": "#e9c400", "D5": "#2b9348", "D6": "#1d6fd6", "D11": "#8e44ad", "D9": "#e64980", "D8": "#8d5524",
      "D7": "#1098ad", "D4": "#82c91e", "D12": "#f08c00", "D13": "#364fc7", "5V": "#d62828", "VIN": "#d62828"}

# ---------------- powerbanka + PD 12 V a sběrnice ----------------
s.rect(30, 20, 150, 80, "#343a40", stroke="#111", rx=10)
s.text(105, 42, "POWERBANKA", size=15, fill="#fff", weight="bold", layer="items")
s.text(105, 64, "+ modul USB-C PD", size=11, fill="#ced4da", layer="items")
s.text(105, 84, "nastavený na 12 V", size=11, fill="#ced4da", layer="items")
V12, G12 = 45, 72
s.wire([(180, V12), (1670, V12)], C["red"], width=6)
s.wire([(180, G12), (1690, G12)], C["black"], width=6)
s.label(330, 30, "+12 V", color=C["red"], size=12)
s.label(400, 92, "GND", color=C["black"], size=12)

# ---------------- Arduino ----------------
U = uno(s, 1000, 680, w=680, h=380, highlight=HL)

# ---------------- H-můstky + čerpadla ----------------
B1 = bts7960(s, 360, 420, name="BTS7960B č. 1")
B2 = bts7960(s, 360, 850, name="BTS7960B č. 2")
P1 = pump(s, 40, 470, "Č1")
P2 = pump(s, 40, 600, "Č2")
P3 = pump(s, 40, 900, "Č3")
P4 = pump(s, 40, 1030, "Č4")

bx_p, bx_g = 290, 310
s.wire([(bx_p, V12), (bx_p, B2["B+"][1]), B2["B+"]], C["red"])
s.wire([(bx_p, B1["B+"][1]), B1["B+"]], C["red"])
s.dot(bx_p, V12, C["red"]); s.dot(bx_p, B1["B+"][1], C["red"])
s.wire([(bx_g, G12), (bx_g, B2["B−"][1]), B2["B−"]], C["black"])
s.wire([(bx_g, B1["B−"][1]), B1["B−"]], C["black"])
s.dot(bx_g, G12, C["black"]); s.dot(bx_g, B1["B−"][1], C["black"])


def pump_wire(p, out, gnd_y):
    s.wire([p["+"], (220, p["+"][1]), (220, out[1]), out], C["red"], width=4)
    s.wire([p["-"], (bx_g, p["-"][1])], C["black"], width=4)
    s.dot(bx_g, p["-"][1], C["black"], r=5)

# kladný vodič čerpadla na výstup polomůstku, záporný na GND
s.wire([P1["+"], (200, P1["+"][1]), (200, B1["M+"][1]), B1["M+"]], C["red"], width=4)
s.wire([P2["+"], (240, P2["+"][1]), (240, B1["M−"][1]), B1["M−"]], C["red"], width=4)
s.wire([P3["+"], (200, P3["+"][1]), (200, B2["M+"][1]), B2["M+"]], C["red"], width=4)
s.wire([P4["+"], (240, P4["+"][1]), (240, B2["M−"][1]), B2["M−"]], C["red"], width=4)
# záporné vodiče všech čerpadel na zem: svislá větev GND vede až k nejnižšímu čerpadlu
low = max(p["-"][1] for p in (P1, P2, P3, P4))
s.wire([(bx_g, B2["B−"][1]), (bx_g, low)], C["black"])
for p in (P1, P2, P3, P4):
    s.wire([p["-"], (bx_g, p["-"][1])], C["black"], width=4)
    s.dot(bx_g, p["-"][1], C["black"], r=5)

# ---------------- DRV8825 + krokový motor ----------------
dx, dy, dw = 640, 110, 180
pitch = 26
dh = 8 * pitch + 50
s.rect(dx + 3, dy + 4, dw, dh, "#000", rx=8, extra='fill-opacity="0.12"')
s.rect(dx, dy, dw, dh, "#6a1b9a", stroke="#3c0d5c", rx=8, sw=2)
s.rect(dx + 60, dy + 70, 60, 60, "#212529", rx=4)
s.text(dx + 90, dy + 155, "DRV8825", size=15, fill="#fff", weight="bold", layer="items")
s.rect(dx + 72, dy + 14, 22, 22, "#dee2e6", rx=11)
s.text(dx + 120, dy + 25, "potenc.", size=10, fill="#e5dbff", layer="items")
LEFTP = ["VMOT", "GND", "B2", "B1", "A1", "A2", "FLT", "GND"]
RIGHTP = ["EN", "M0", "M1", "M2", "RST", "SLP", "STEP", "DIR"]
D = {}
for i, n in enumerate(LEFTP):
    D["L:" + n + ("2" if (n == "GND" and i > 1) else "")] = s.pin(dx + 12, dy + 32 + i * pitch, n, "left", size=11)
for i, n in enumerate(RIGHTP):
    D[n] = s.pin(dx + dw - 12, dy + 32 + i * pitch, n, "right", size=11)

# krokový motor
mx, my = 400, 120
s.rect(mx + 3, my + 4, 150, 150, "#000", rx=12, extra='fill-opacity="0.12"')
s.rect(mx, my, 150, 150, "#495057", stroke="#212529", rx=12)
s.circle(mx + 75, my + 75, 40, "#868e96", stroke="#343a40")
s.circle(mx + 75, my + 75, 8, "#dee2e6")
s.text(mx + 75, my + 170, "KROKOVÝ MOTOR (12 V)", size=12, fill="#212529", weight="bold", layer="items")
cols = {"A1": C["black"], "A2": C["green"], "B1": C["red"], "B2": C["blue"]}
for i, n in enumerate(["B2", "B1", "A1", "A2"]):
    py = D["L:" + n][1]
    s.wire([(mx + 150, my + 45 + i * 20), (600 - i * 12, my + 45 + i * 20), (600 - i * 12, py), D["L:" + n]], cols[n], width=4)

# VMOT, GND a kondenzátor 100 µF
vm = D["L:VMOT"]; gg = D["L:GND"]
s.wire([(620, V12), (620, vm[1]), vm], C["red"])
s.wire([(632, G12), (632, gg[1]), gg], C["black"], width=4)
s.dot(620, V12, C["red"]); s.dot(632, G12, C["black"])
# kondenzátor nad driverem
cx0 = 700
s.wire([(cx0, V12), (cx0, 92)], C["red"], width=3)
s.rect(cx0 - 14, 92, 46, 22, "#1c3d7a", stroke="#0b2b66", rx=5, layer="top")
s.text(cx0 + 9, 103, "100 µF", size=10, fill="#fff", weight="bold")
s.dot(cx0, V12, C["red"], r=5)
s.wire([(cx0 + 18, 92), (cx0 + 18, G12)], C["black"], width=3)
s.dot(cx0 + 18, G12, C["black"], r=5)
s.label(cx0 + 95, 103, "+ na 12 V", color="#1c3d7a", size=11)

# ---------------- 5 V sběrnice (logika) ----------------
Y5 = 395
p5 = U["5V"]
s.wire([p5, (p5[0], 1150), (760, 1150), (760, Y5), (690, Y5)], C["red"])
s.label(800, Y5 - 16, "5 V z Arduina", color=C["red"], size=11)
for B in (B1, B2):
    s.wire([B["R_EN"], (690, B["R_EN"][1]), (690, B["VCC"][1]), B["VCC"]], C["red"], width=4)
    s.wire([B["L_EN"], (690, B["L_EN"][1])], C["red"], width=4)
    s.dot(690, B["L_EN"][1], C["red"], r=5)
s.wire([(690, Y5), (690, B2["R_EN"][1])], C["red"], width=4)
s.dot(690, B1["R_EN"][1], C["red"], r=5); s.dot(690, Y5, C["red"], r=5)
s.dot(760, Y5, C["red"], r=5)
r1, r2 = D["RST"], D["SLP"]
s.wire([r1, (840, r1[1]), (840, r2[1]), r2], C["red"], width=4)
s.wire([(840, r2[1]), (840, Y5), (760, Y5)], C["red"], width=4)
s.dot(840, r2[1], C["red"], r=5)

# ---------------- GND logiky + společná zem ----------------
pg = U["GND_b"]
s.wire([pg, (pg[0], 1170), (720, 1170), (720, B1["GND"][1]), B1["GND"]], C["black"])
s.wire([B2["GND"], (720, B2["GND"][1])], C["black"], width=4)
s.dot(720, B2["GND"][1], C["black"], r=5)
pg2 = U["GND_b_b"]
s.wire([pg2, (pg2[0], 1190), (1690, 1190), (1690, G12), (1670, G12)], C["black"])
pv = U["VIN"]
s.wire([pv, (pv[0], 1170 - 5), (1670, 1165), (1670, V12)], C["red"])
s.dot(1670, V12, C["red"])

# ---------------- signály ----------------
def route(src, cx, level, tgt, color):
    s.wire([src, (cx, src[1]), (cx, level), (tgt[0], level), tgt], color, width=4)

route(B1["RPWM"], 860, 540, U["D3"], C["yellow"])
route(B1["LPWM"], 880, 555, U["D5"], C["green"])
route(B2["RPWM"], 900, 570, U["D6"], C["blue"])
route(B2["LPWM"], 920, 645, U["D11"], C["purple"])
route(D["DIR"], 1040, 615, U["D8"], C["brown"])
route(D["STEP"], 1060, 630, U["D9"], C["pink"])
route(D["EN"], 1120, 585, U["D7"], C["cyan"])
route(D["M0"], 1100, 525, U["D4"], C["lime"])
route(D["M1"], 1080, 660, U["D12"], C["orange"])
route(D["M2"], 1140, 672, U["D13"], C["navy"])

s.label(150, 440, "čerpadla: + na M+ / M−, − na GND", color="#7f1d1d", size=11)

open(sys.argv[2], "w").write(svg_doc(s))
