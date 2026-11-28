import sys
sys.path.insert(0, sys.argv[1])
from svglib import *
out = sys.argv[2]

# ---------- BTS7960B pinout ----------
s = Svg(1100, 420, grid=False)
P = bts7960(s, 300, 80, name="BTS7960B", w=320, h=260)
notes_l = [("B+", "+ napájení motorů (6–27 V)", C["red"]),
           ("B−", "− napájení motorů (GND)", C["black"]),
           ("M+", "motor – vývod 1", C["grey"]),
           ("M−", "motor – vývod 2", C["grey"])]
for n, t, c in notes_l:
    x, y = P[n]
    s.wire([(x, y), (220, y)], c, width=3)
    s.text(212, y, t, size=14, fill="#212529", anchor="end", weight="bold")
notes_r = {"RPWM": "PWM – točení směrem 1 (výstup M+)", "LPWM": "PWM – točení směrem 2 (výstup M−)",
           "R_EN": "povolení pravé půlky (log. 1)", "L_EN": "povolení levé půlky (log. 1)",
           "R_IS": "měření proudu – nezapojovat", "L_IS": "měření proudu – nezapojovat",
           "VCC": "napájení logiky 3,3–5 V", "GND": "zem logiky"}
for n, t in notes_r.items():
    x, y = P[n]
    s.wire([(x, y), (x + 40, y)], "#868e96", width=2)
    s.text(x + 48, y, t, size=13, fill="#212529", anchor="start")
s.text(460, 30, "H-můstek BTS7960B (modul IBT-2)", size=18, fill="#212529", weight="bold")
open(out + "/bts7960_pinout.svg", "w").write(svg_doc(s))

# ---------- ESP32-S3 pinout ----------
s = Svg(900, 940, grid=False)
HL = {"GPIO4": "#e9c400", "GPIO5": "#2b9348", "GPIO6": "#1d6fd6", "GPIO7": "#8e44ad", "3V3": "#f08c00", "5V": "#d62828",
      "GPIO35": "#adb5bd", "GPIO36": "#adb5bd", "GPIO37": "#adb5bd"}
E, eh = esp32s3(s, 640, 30, w=210, highlight=HL)
legend = [("#e9c400", "GPIO4 – levý můstek RPWM"), ("#2b9348", "GPIO5 – levý můstek LPWM"),
          ("#1d6fd6", "GPIO6 – pravý můstek RPWM"), ("#8e44ad", "GPIO7 – pravý můstek LPWM"),
          ("#f08c00", "3V3 – napájení logiky můstků"), ("#adb5bd", "GPIO35–37 – obsazené pamětí PSRAM, nepoužívat")]
for i, (c, t) in enumerate(legend):
    y = 120 + i * 34
    s.rect(30, y - 11, 22, 22, c, rx=4, layer="top")
    s.text(62, y, t, size=14, fill="#212529", anchor="start", weight="bold")
notes = ["Logické úrovně 3,3 V – na piny nikdy nepouštějte 5 V!",
         "Program nahrávejte přes konektor COM (převodník CH343).",
         "Piny GPIO0, 3, 45, 46 ovlivňují start – raději nepoužívat.",
         "GPIO19/20 = nativní USB, GPIO43/44 = TX/RX."]
for i, t in enumerate(notes):
    s.text(30, 360 + i * 26, "• " + t, size=13, fill="#495057", anchor="start")
s.text(500, 14, "", size=4)
open(out + "/esp32s3_pinout.svg", "w").write(svg_doc(s))

# ---------- BMP280 modul ----------
s = Svg(520, 360, grid=False)
x, y, w, h = 110, 30, 300, 240
s.rect(x + 4, y + 5, w, h, "#000", rx=12, extra='fill-opacity="0.15"')
s.rect(x, y, w, h, "#6f2dbd", stroke="#3c1361", rx=12, sw=3)
for (cx, cy) in [(x + 40, y + 40), (x + w - 40, y + 40)]:
    s.circle(cx, cy, 18, "#f1f3f5", stroke="#3c1361", sw=2)
s.rect(x + w / 2 - 22, y + 50, 44, 44, "#e9ecef", stroke="#868e96", rx=4)
s.circle(x + w / 2 - 10, y + 62, 3, "#495057")
for i in range(3):
    s.rect(x + 70 + i * 60, y + 120, 26, 12, "#d0bfff", rx=2)
s.text(x + w / 2, y + 150, "GY-BMP280", size=16, fill="#fff", weight="bold", layer="items")
names = ["VCC", "GND", "SCL", "SDA", "CSB", "SDO"]
for i, n in enumerate(names):
    px = x + 35 + i * 46
    s.rect(px - 9, y + h - 34, 18, 18, "#c9a227", stroke="#8a6d1a", rx=9)
    s.text(px, y + h - 52, n, size=12, fill="#fff", weight="bold", layer="items")
    s.rect(px - 3, y + h - 16, 6, 70, "#adb5bd", layer="items")
s.label(x + w / 2, y + h + 70, "VCC = 3,3 V (ne 5 V!)", color="#6f2dbd", size=14)
open(out + "/bmp280_modul.svg", "w").write(svg_doc(s))
