import sys
sys.path.insert(0, sys.argv[1])
from svglib import *

s = Svg(1500, 1090, fs=1.35)
HL = {"GPIO4": "#e9c400", "GPIO5": "#2b9348", "GPIO6": "#1d6fd6", "GPIO7": "#8e44ad", "3V3": "#f08c00", "GND": "#555"}

# ---- powerbanka, výstup USB-C 1 pro motory + PD modul ----
s.rect(30, 30, 190, 90, "#343a40", stroke="#111", rx=14)
s.text(125, 62, "POWERBANKA", size=15, fill="#fff", weight="bold", layer="items")
s.text(125, 88, "USB-C 1 → motory", size=12, fill="#ced4da", layer="items")
# PD modul
s.rect(300, 40, 130, 70, "#1e4fa3", stroke="#0b2b66", rx=6)
s.text(365, 62, "USB-C PD", size=13, fill="#fff", weight="bold", layer="items")
s.text(365, 82, "nastaveno 12 V", size=11, fill="#dbe4ff", layer="items")
s.rect(286, 60, 20, 30, "#adb5bd", stroke="#495057", rx=6)
pd_plus = (430, 58)
pd_minus = (430, 92)
for p, n, c, dy in ((pd_plus, "+12V", "#d62828", -16), (pd_minus, "GND", "#222", 18)):
    s.circle(p[0], p[1], 5, "#c9a227", stroke="#495057", sw=1)
    s.text(p[0] + 4, p[1] + dy, n, size=10, fill=c, weight="bold", anchor="start", layer="items")
s.wire([(220, 75), (286, 75)], "#495057", width=9)  # USB-C kabel

# ---- H-můstky ----
L = bts7960(s, 560, 180, name="BTS7960B – LEVÝ")
R = bts7960(s, 560, 600, name="BTS7960B – PRAVÝ")

# ---- motory ----
ML1 = motor(s, 60, 190, "M1 levý přední")
ML2 = motor(s, 60, 330, "M2 levý zadní")
MR1 = motor(s, 60, 610, "M3 pravý přední")
MR2 = motor(s, 60, 750, "M4 pravý zadní")

# ---- ESP32-S3 ----
E, eh = esp32s3(s, 1180, 100, highlight=HL)

# ---- napájení motorů 12 V: PD -> B+/B- obou můstků ----
bp_x, bm_x = 470, 490
s.wire([pd_plus, (bp_x, 58), (bp_x, R["B+"][1]), R["B+"]], C["red"])
s.wire([(bp_x, L["B+"][1]), L["B+"]], C["red"])
s.wire([pd_minus, (bm_x, 92), (bm_x, R["B−"][1]), R["B−"]], C["black"])
s.wire([(bm_x, L["B−"][1]), L["B−"]], C["black"])
s.dot(bp_x, L["B+"][1], C["red"])
s.dot(bm_x, L["B−"][1], C["black"])

# ---- motory -> M+/M- (dva motory paralelně na jeden můstek) ----
def motor_pair(m1, m2, br, cx_plus, cx_minus):
    s.wire([m1["+"], (cx_plus, m1["+"][1]), (cx_plus, br["M+"][1]), br["M+"]], C["red"], width=4)
    s.wire([m2["+"], (cx_plus, m2["+"][1]), (cx_plus, br["M+"][1])], C["red"], width=4)
    s.wire([m1["-"], (cx_minus, m1["-"][1]), (cx_minus, br["M−"][1]), br["M−"]], C["black"], width=4)
    s.wire([m2["-"], (cx_minus, m2["-"][1]), (cx_minus, br["M−"][1])], C["black"], width=4)
    s.dot(cx_plus, br["M+"][1], C["red"], r=5)
    s.dot(cx_minus, br["M−"][1], C["black"], r=5)

motor_pair(ML1, ML2, L, 300, 330)
motor_pair(MR1, MR2, R, 300, 330)

# ---- logika: GPIO -> RPWM/LPWM ----
def go(src, dst, color, chx):
    s.wire([src, (chx, src[1]), (chx, dst[1]), dst], color, width=4)

go(L["RPWM"], E["L:GPIO4"], C["yellow"], 1080)
go(L["LPWM"], E["L:GPIO5"], C["green"], 1060)
go(R["RPWM"], E["L:GPIO6"], C["blue"], 1020)
go(R["LPWM"], E["L:GPIO7"], C["purple"], 1000)

# ---- 3V3 -> R_EN, L_EN, VCC (propojky na liště) ----
def en_bridge(br, x_off):
    xb = br["R_EN"][0] + x_off
    s.wire([br["R_EN"], (xb, br["R_EN"][1]), (xb, br["VCC"][1]), br["VCC"]], C["orange"], width=4)
    s.wire([br["L_EN"], (xb, br["L_EN"][1])], C["orange"], width=4)
    s.dot(xb, br["L_EN"][1], C["orange"], r=5)
    return (xb, br["VCC"][1])

lb = en_bridge(L, 30)
rb = en_bridge(R, 30)
v3 = E["L:3V3"]
s.wire([v3, (1120, v3[1]), (1120, 560), (lb[0] + 0, 560), (lb[0], lb[1])], C["orange"], width=4)
s.wire([(lb[0], 560), (lb[0], rb[1])], C["orange"], width=4)
s.dot(lb[0], 560, C["orange"], r=5)

# ---- GND logiky ----
g = E["L:GND"]
s.wire([L["GND"], (960, L["GND"][1]), (960, g[1]), g], C["black"], width=4)
s.wire([R["GND"], (960, R["GND"][1])], C["black"], width=4)
s.dot(960, R["GND"][1], C["black"], r=5)

# ---- tatáž powerbanka, výstup USB-A pro ESP32-S3 ----
s.rect(1110, 965, 270, 112, "#343a40", stroke="#111", rx=14)
s.text(1245, 990, "POWERBANKA", size=15, fill="#fff", weight="bold", layer="items")
s.text(1245, 1016, "(stejná jako vlevo nahoře)", size=12, fill="#ced4da", layer="items")
s.text(1245, 1042, "USB-A 5 V → ESP32-S3", size=10, fill="#ced4da", layer="items")
s.text(1245, 1062, "USB-C 2 → Arduino (obr. 3)", size=10, fill="#ced4da", layer="items")
s.wire([(1225, 965), (1225, 100 + eh + 12)], "#495057", width=9)

# popisky
s.label(760, 140, "levá strana roveru", color="#7f1d1d")
s.label(760, 560 - 0, "pravá strana roveru", color="#7f1d1d")
s.label(400, 150, "12 V pro motory", color=C["red"])
s.label(840, 990, "Společná zem: GND ESP32-S3 spojte s GND obou můstků", color="#222", size=12)

open(sys.argv[2], "w").write(svg_doc(s))
