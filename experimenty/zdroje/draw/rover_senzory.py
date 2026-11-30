"""Obr. 3 návodu Rover: senzory, microSD a převodník úrovní k Arduinu Uno.

Rozložení je zvolené tak, aby se vodiče co nejméně křížily:
- senzory jsou zleva doprava v pořadí pinů Arduina, na které vedou (SCL/SDA, D13–D11 + D4, D3, D2, A3),
- napájecí lišty (GND, 5 V, 3,3 V) jsou pod senzory a napájejí se z Arduina po levé straně,
- Arduino je napájené z výstupu USB-C 2 powerbanky kabelem USB-C – USB-B
  (náhradní varianta: 12 V z modulu USB-C PD do pinu VIN je jen v poznámce).
"""
import sys
sys.path.insert(0, sys.argv[1])
from svglib import *

FS = 1.4
W, H = 1610, 1290
s = Svg(W, H, fs=FS)
HL = {"SCL": "#1098ad", "SDA": "#82c91e", "D13": "#e64980", "D12": "#8d5524", "D11": "#1d6fd6", "D4": "#8e44ad",
      "D3": "#e9c400", "D2": "#2b9348", "A3": "#f08c00", "5V": "#d62828", "3V3": "#f08c00"}

U = uno(s, 420, 770, w=1000, h=400, pitch=40, highlight=HL)

# ---------------- napájecí lišty ----------------
RG, R5, R3 = 600, 632, 664          # GND, 5 V, 3,3 V
RX0, RX1 = 100, 1520
for y, c in ((RG, C["black"]), (R5, C["red"]), (R3, C["orange"])):
    s.wire([(RX0, y), (RX1, y)], c, width=7)
for y, t, c in ((RG, "GND", C["black"]), (R5, "5 V", C["red"]), (R3, "3,3 V", C["orange"])):
    s.label(1395, y, t, color=c, size=12)
s.label(1380, 700, "lišty = okraj nepájivého pole", color="#495057", size=11)
# napájení lišt z Arduina (spodní lišta: 3V3, 5V, GND) – vedeno vlevo kolem
for pin, lane, xl, ry, col in (("3V3", 1200, 60, R3, C["orange"]), ("5V", 1222, 40, R5, C["red"]),
                               ("GND_b", 1244, 20, RG, C["black"])):
    p = U[pin]
    s.wire([p, (p[0], lane), (xl, lane), (xl, ry), (RX0, ry)], col, width=5)

# ---------------- powerbanka (USB-C 2) → Arduino ----------------
s.rect(110, 790, 220, 130, "#343a40", stroke="#111", rx=14)
s.text(220, 822, "POWERBANKA", size=15, fill="#fff", weight="bold", layer="items")
s.text(220, 848, "(stejná jako na obr. 2)", size=11, fill="#ced4da", layer="items")
s.text(220, 872, "USB-A → ESP32-S3 (obr. 2)", size=10, fill="#ced4da", layer="items")
s.text(220, 896, "USB-C 2 (5 V) → Arduino", size=10, fill="#ced4da", layer="items")
s.rect(322, 841, 22, 20, "#adb5bd", stroke="#495057", rx=8)               # port USB-C
s.wire([(344, 851), (396, 851)], "#1d6fd6", width=12)                      # modrý kabel
s.label(300, 960, "kabel USB-C – USB-B", color="#1d6fd6", size=11)
s.label(240, 1010, "Když powerbanka nedá modulu PD 12 V:", color="#c92a2a", size=11)
s.label(240, 1036, "12 V z modulu PD → VIN, GND → GND", color="#c92a2a", size=11)
s.label(240, 1062, "(USB kabel pak odpojte, viz text)", color="#c92a2a", size=11)

PIN_Y = 330
BOX_H = 170


def sensor_box(x, w, fill, edge, title, sub, xs, pins, title_col="#fff", pin_lab="#fff", deco=None, y_pin=PIN_Y):
    y = y_pin - BOX_H
    s.rect(x + 3, y + 4, w, BOX_H, "#000", rx=8, extra='fill-opacity="0.12"')
    s.rect(x, y, w, BOX_H, fill, stroke=edge, rx=8, sw=2)
    s.text(x + w / 2, y + 24, title, size=15, fill=title_col, weight="bold", layer="items")
    if sub:
        s.text(x + w / 2, y + 48, sub, size=11, fill=title_col, layer="items")
    if deco:
        deco(x, y + 62, w)
    return {n: s.pin(px, y_pin, n, "bottom", size=11, lab_color=pin_lab) for n, px in zip(pins, xs)}


def drop(p, rail_y, color, w=4, y0=None):
    s.wire([p, (p[0], rail_y)], color, width=w)
    s.dot(p[0], rail_y, color, r=6)


def sig(p, lane, tgt, color):
    s.wire([p, (p[0], lane), (tgt[0], lane), tgt], color, width=4)


# ---------------- BMP280 + převodník úrovní ----------------
bx = [260, 304, 348, 392, 436, 480]
B = sensor_box(236, 268, "#6f2dbd", "#3c1361", "BMP280", "tlak + teplota", bx,
               ["VCC", "GND", "SCL", "SDA", "CSB", "SDO"],
               deco=lambda x, y, w: s.rect(x + w / 2 - 14, y, 28, 28, "#dee2e6", stroke="#868e96", rx=3))
s.label(370, 130, "napájení jen 3,3 V!", color="#6f2dbd", size=12)

lx = [172, 216, 260, 304, 348, 392]
LT, LB = 412, 568                    # y pinů převodníku: nahoře LV (3,3 V), dole HV (5 V)
s.rect(152 + 3, LT - 14 + 4, 260, LB - LT + 28, "#000", rx=6, extra='fill-opacity="0.12"')
s.rect(152, LT - 14, 260, LB - LT + 28, "#1c3f94", stroke="#0b2257", rx=6, sw=2)
s.text(282, (LT + LB) / 2 - 10, "převodník úrovní", size=12, fill="#fff", weight="bold", layer="items")
s.text(282, (LT + LB) / 2 + 10, "LV 3,3 V ↔ HV 5 V", size=11, fill="#dbe4ff", layer="items")
LV = {n: s.pin(x, LT, n, "top", size=9) for n, x in zip(["LV1", "LV2", "LV", "GND", "LV3", "LV4"], lx)}
HV = {n: s.pin(x, LB, n, "bottom", size=9) for n, x in zip(["HV1", "HV2", "HV", "GND", "HV3", "HV4"], lx)}
# BMP280 → převodník (svisle rovně)
s.wire([B["VCC"], LV["LV"]], C["orange"], width=4)  # VCC i LV = 3,3 V
s.wire([B["GND"], LV["GND"]], C["black"], width=4)
s.wire([B["SCL"], LV["LV3"]], C["cyan"], width=4)
s.wire([B["SDA"], LV["LV4"]], C["lime"], width=4)
# 3,3 V pro BMP280 a stranu LV převodníku
s.wire([(260, 368), (124, 368), (124, R3)], C["orange"], width=4)
s.dot(260, 368, C["orange"], r=6); s.dot(124, R3, C["orange"], r=6)
drop(B["CSB"], R3, C["orange"])
drop(B["SDO"], RG, C["black"])
# strana HV
drop(HV["HV"], R5, C["red"])
drop(HV["GND"], RG, C["black"])
sig(HV["HV3"], 712, U["SCL"], C["cyan"])
sig(HV["HV4"], 696, U["SDA"], C["lime"])

# ---------------- microSD ----------------
mx = [620, 666, 712, 758, 804, 850]
M = sensor_box(594, 282, "#1c4fb0", "#0b2b66", "microSD modul", "čtečka karty", mx,
               ["GND", "VCC", "MISO", "MOSI", "SCK", "CS"],
               deco=lambda x, y, w: s.rect(x + 60, y, w - 120, 34, "#adb5bd", stroke="#495057", rx=3))
drop(M["GND"], RG, C["black"]); drop(M["VCC"], R5, C["red"])
sig(M["SCK"], 686, U["D13"], C["pink"])
sig(M["MOSI"], 704, U["D11"], C["blue"])
sig(M["MISO"], 722, U["D12"], C["brown"])
sig(M["CS"], 740, U["D4"], C["purple"])


def grill(x, y, w):
    for i in range(3):
        for j in range(4):
            s.rect(x + 22 + j * 32, y + i * 16, 22, 9, "#ced4da", rx=2)


# ---------------- AM2302 ----------------
A = sensor_box(912, 180, "#f1f3f5", "#868e96", "AM2302", "(čip DHT22)", [942, 1002, 1062], ["+", "DATA", "−"],
               title_col="#212529", pin_lab="#212529", deco=grill)
drop(A["+"], R5, C["red"]); drop(A["−"], RG, C["black"])
resistor_h(s, 942, 1002, 380, "10 kΩ", body=40)
s.dot(942, 380, C["red"], r=5); s.dot(1002, 380, C["yellow"], r=5)
sig(A["DATA"], 722, U["D3"], C["yellow"])

# ---------------- TLE4905L ----------------
T = sensor_box(1130, 180, "#c62828", "#7f1d1d", "TLE4905L", "Hallův senzor", [1160, 1220, 1280], ["VS", "GND", "Q"],
               deco=lambda x, y, w: s.rect(x + w / 2 - 18, y, 36, 26, "#212529", rx=4))
drop(T["VS"], R5, C["red"]); drop(T["GND"], RG, C["black"])
s.wire([T["Q"], (1280, 380), (1336, 380)], C["green"], width=4)
s.dot(1280, 380, C["green"], r=5)
resistor_v(s, 1336, 380, R5, "10 kΩ", label_side="right")
s.dot(1336, R5, C["red"], r=6)
sig(T["Q"], 740, U["D2"], C["green"])

# ---------------- fotorezistor ----------------
fx = 1452
s.rect(fx - 34, 150, 68, 68, "#f8f0e3", stroke="#b08968", rx=34, sw=2)
s.raw(f'<path d="M {fx - 18} 174 h 8 v 20 h 8 v -20 h 8 v 20 h 8" fill="none" stroke="#c0392b" stroke-width="3"/>')
s.text(fx, 112, "fotorezistor", size=13, fill="#212529", weight="bold", layer="items")
s.text(fx, 132, "GL5549", size=11, fill="#495057", layer="items")
s.wire([(fx - 14, 218), (fx - 14, R5)], "#868e96", width=3)
s.dot(fx - 14, R5, C["red"], r=6)
s.wire([(fx + 14, 218), (fx + 14, 420)], "#868e96", width=3)
resistor_v(s, fx + 14, 420, 560, "10 kΩ", label_side="right")
s.wire([(fx + 14, 560), (fx + 14, RG)], "#868e96", width=3)
s.dot(fx + 14, RG, C["black"], r=6)
s.dot(fx + 14, 420, C["orange"], r=6)
a3 = U["A3"]
s.wire([(fx + 14, 420), (1580, 420), (1580, 1266), (a3[0], 1266), a3], C["orange"], width=4)
s.label(1548, 396, "do A3", color=C["orange"], size=11)

open(sys.argv[2], "w").write(svg_doc(s))
