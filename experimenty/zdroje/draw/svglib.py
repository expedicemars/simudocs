"""Malá knihovna pro kreslení zapojovacích schémat ve stylu 'breadboard view'."""
import html

FONT = "Adwaita Sans, BreezeSans, DejaVu Sans, sans-serif"
MONO = "Adwaita Mono, DejaVu Sans Mono, monospace"

C = dict(
    red="#d62828", black="#222222", orange="#f08c00", yellow="#e9c400",
    green="#2b9348", blue="#1d6fd6", purple="#8e44ad", brown="#8d5524",
    pink="#e64980", cyan="#1098ad", grey="#868e96", white="#ffffff",
    lime="#82c91e", navy="#364fc7",
)


def esc(s):
    return html.escape(str(s))


class Svg:
    def __init__(self, w, h, grid=True, fs=1.0):
        self.w, self.h = w, h
        self.fs = fs     # zvětšení všech písem (kvůli čitelnosti po vytištění)
        self.back = []   # pozadí
        self.wires = []  # vodiče (pod moduly kvůli přehlednosti? ne – nad)
        self.items = []  # moduly
        self.top = []    # popisky / tečky
        if grid:
            self.back.append(f'<rect width="{w}" height="{h}" fill="#fbfcfd"/>')
            for x in range(0, w + 1, 20):
                self.back.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="#e8edf2" stroke-width="1"/>')
            for y in range(0, h + 1, 20):
                self.back.append(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="#e8edf2" stroke-width="1"/>')
        else:
            self.back.append(f'<rect width="{w}" height="{h}" fill="#ffffff"/>')

    # ---------- základní prvky ----------
    def text(self, x, y, s, size=14, fill="#222", anchor="middle", weight="normal", family=FONT, layer="top", rotate=None, italic=False):
        size = round(size * self.fs, 1)
        tr = f' transform="rotate({rotate} {x} {y})"' if rotate else ""
        st = ' font-style="italic"' if italic else ""
        el = (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{fill}" '
              f'text-anchor="{anchor}" font-weight="{weight}" dominant-baseline="middle"{tr}{st}>{esc(s)}</text>')
        getattr(self, layer).append(el)

    def rect(self, x, y, w, h, fill, stroke="none", rx=6, sw=2, layer="items", extra=""):
        getattr(self, layer).append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')

    def circle(self, x, y, r, fill, stroke="none", sw=2, layer="items"):
        getattr(self, layer).append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def raw(self, s, layer="items"):
        getattr(self, layer).append(s)

    def wire(self, pts, color, width=5, dashed=False):
        d = "M " + " L ".join(f"{x} {y}" for x, y in pts)
        dash = ' stroke-dasharray="10 7"' if dashed else ""
        # bílá "halo" linka, aby se křížení dala rozlišit
        self.wires.append(f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="{width + 4}" stroke-linecap="round" stroke-linejoin="round"/>')
        self.wires.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{dash}/>')

    def dot(self, x, y, color, r=6):
        self.top.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" stroke="#fff" stroke-width="1.5"/>')

    def label(self, x, y, s, color="#222", size=13, anchor="middle", bg="#ffffff"):
        fsz = size * self.fs
        w = len(str(s)) * fsz * 0.58 + 10
        x0 = x - w / 2 if anchor == "middle" else (x if anchor == "start" else x - w)
        self.top.append(f'<rect x="{x0}" y="{y - fsz * 0.75}" width="{w}" height="{fsz * 1.5}" rx="4" fill="{bg}" fill-opacity="0.92" stroke="{color}" stroke-width="1.2"/>')
        tx = x if anchor == "middle" else (x0 + 5 if anchor == "start" else x - 5)
        self.text(tx, y + 1, s, size=size, fill=color, anchor=anchor, weight="bold")

    # ---------- piny ----------
    def pin(self, x, y, name, side, color="#c9a227", lab_color="#fff", size=11, highlight=None):
        """Pin = zlatá ploška; popisek dovnitř modulu."""
        self.items.append(f'<rect x="{x - 5}" y="{y - 5}" width="10" height="10" rx="2" fill="#2b2b2b"/>')
        self.items.append(f'<circle cx="{x}" cy="{y}" r="3.2" fill="{color}"/>')
        off = 12 * max(1.0, self.fs * 0.9)
        if side == "left":
            tx, anc, rot = x + off, "start", None
        elif side == "right":
            tx, anc, rot = x - off, "end", None
        elif side == "top":
            tx, anc, rot = x, "end", -90
        else:
            tx, anc, rot = x, "start", -90
        ty = y
        if side == "top":
            ty = y + off
        if side == "bottom":
            ty = y - off
        if highlight:
            hs = size * self.fs
            w = len(name) * hs * 0.62 + 6
            if side in ("left", "right"):
                hx = tx - 3 if anc == "start" else tx - w + 3
                self.items.append(f'<rect x="{hx}" y="{y - hs * 0.72}" width="{w}" height="{hs * 1.44}" rx="3" fill="{highlight}"/>')
            else:
                hy = ty - 3 if side == "bottom" else ty - w + 3
                if side == "bottom":
                    hy = ty - w + 3
                else:
                    hy = ty - 3
                self.items.append(f'<rect x="{x - hs * 0.72}" y="{hy}" width="{hs * 1.44}" height="{w}" rx="3" fill="{highlight}"/>')
        self.text(tx, ty, name, size=size, fill=lab_color, anchor=anc, weight="bold", family=FONT, layer="items", rotate=rot)
        return (x, y)


def svg_doc(s: Svg):
    body = "\n".join(s.back + s.items + s.wires + s.top)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" '
            f'viewBox="0 0 {s.w} {s.h}">\n{body}\n</svg>\n')


# ---------------- moduly ----------------

def module_header(s, x, y, w, h, pcb, edge, title, sub=None, title_color="#fff", rx=10):
    s.rect(x + 4, y + 5, w, h, "#000", rx=rx, extra='fill-opacity="0.12"')
    s.rect(x, y, w, h, pcb, stroke=edge, rx=rx, sw=2.5)
    # montážní díry
    for (cx, cy) in [(x + 14, y + 14), (x + w - 14, y + 14), (x + 14, y + h - 14), (x + w - 14, y + h - 14)]:
        s.circle(cx, cy, 6, "#f1f3f5", stroke=edge, sw=1.5)


def bts7960(s, x, y, name="BTS7960B", w=300, h=250, pin_side="right", term_side="left"):
    """H-můstek BTS7960B: červená deska, chladič, svorkovnice B+ B- M+ M-, lišta 8 pinů."""
    pcb, edge = "#c62828", "#7f1d1d"
    module_header(s, x, y, w, h, pcb, edge, name)
    # chladič
    hx, hy, hw, hh = x + 70, y + 40, w - 140, h - 80
    s.rect(hx, hy, hw, hh, "#3a3f44", stroke="#1f2326", rx=4)
    for i in range(7):
        fx = hx + 8 + i * (hw - 16) / 6
        s.raw(f'<line x1="{fx}" y1="{hy + 6}" x2="{fx}" y2="{hy + hh - 6}" stroke="#5c636a" stroke-width="5"/>')
    s.text(x + w / 2, y + h - 22, name, size=15, fill="#fff", weight="bold", layer="items")
    pins = {}
    # svorkovnice (modrá)
    names = ["B+", "B−", "M+", "M−"]
    if term_side == "left":
        tx = x - 8
        s.rect(tx - 22, y + 40, 34, 4 * 36 + 8, "#1e6fd9", stroke="#0b3d91", rx=4)
        for i, n in enumerate(names):
            py = y + 62 + i * 36
            s.circle(tx - 5, py, 10, "#d0d5da", stroke="#495057", sw=1.5)
            s.raw(f'<line x1="{tx - 11}" y1="{py}" x2="{tx + 1}" y2="{py}" stroke="#495057" stroke-width="2.5"/>')
            s.text(tx + 26, py, n, size=14, fill="#fff", weight="bold", anchor="start", layer="items")
            pins[n] = (tx - 22, py)
    # pinová lišta
    pnames = ["RPWM", "LPWM", "R_EN", "L_EN", "R_IS", "L_IS", "VCC", "GND"]
    if pin_side == "right":
        px = x + w
        for i, n in enumerate(pnames):
            py = y + 38 + i * 25
            pins[n] = s.pin(px, py, n, "right", size=12)
    return pins


def motor(s, x, y, label="M", w=150, h=56, flip=False):
    """DC motor s převodovkou (25GA-370): stříbrný motor + zlatá převodovka + hřídel. Vývody vpravo."""
    s.rect(x + 3, y + 4, w, h, "#000", rx=10, extra='fill-opacity="0.12"')
    s.rect(x, y, w * 0.58, h, "#b8c0c8", stroke="#6c757d", rx=10)
    s.rect(x + w * 0.58, y + 4, w * 0.36, h - 8, "#d4a72c", stroke="#8a6d1a", rx=4)
    s.rect(x - 14, y + h / 2 - 4, 16, 8, "#868e96", rx=2)
    short, _, rest = label.partition(" ")
    s.text(x + w * 0.29, y + h / 2, short, size=16, fill="#212529", weight="bold", layer="items")
    if rest:
        s.text(x + w * 0.45, y + h + 16, rest, size=12, fill="#495057", weight="bold", layer="items")
    p1 = (x + w, y + h / 2 - 12)
    p2 = (x + w, y + h / 2 + 12)
    s.rect(x + w * 0.94, y + h / 2 - 18, 14, 36, "#495057", rx=3)
    for p in (p1, p2):
        s.circle(p[0] + 3, p[1], 4, "#c9a227")
    return {"+": (p1[0] + 3, p1[1]), "-": (p2[0] + 3, p2[1])}


def pump(s, x, y, label, w=110, h=70):
    s.rect(x + 3, y + 4, w, h, "#000", rx=12, extra='fill-opacity="0.12"')
    s.rect(x, y, w, h, "#f8f9fa", stroke="#495057", rx=12, sw=2)
    s.rect(x + w * 0.62, y - 16, 16, 18, "#adb5bd", stroke="#495057", rx=3)
    s.text(x + w / 2 - 8, y + h / 2 - 9, "ČERPADLO", size=12, fill="#212529", weight="bold", layer="items")
    s.text(x + w / 2 - 8, y + h / 2 + 11, label, size=13, fill="#1d6fd6", weight="bold", layer="items")
    p1 = (x + w, y + h / 2 - 12)
    p2 = (x + w, y + h / 2 + 12)
    for p in (p1, p2):
        s.circle(p[0], p[1], 4.5, "#c9a227", stroke="#495057", sw=1)
    s.text(p1[0] - 10, p1[1], "+", size=13, fill="#d62828", weight="bold", layer="items")
    s.text(p2[0] - 10, p2[1], "−", size=15, fill="#222", weight="bold", layer="items")
    return {"+": p1, "-": p2}


def resistor_h(s, x1, x2, y, label="10 kΩ", body=52, layer="top"):
    """Rezistor vodorovně mezi x1 a x2 (vývody), tělo uprostřed."""
    mid = (x1 + x2) / 2
    L = getattr(s, layer)
    L.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="#868e96" stroke-width="3"/>')
    L.append(f'<rect x="{mid - body / 2}" y="{y - 8}" width="{body}" height="16" rx="7" fill="#e9d8a6" stroke="#9c7a3c" stroke-width="1.5"/>')
    st = body / 2 - 8
    for i, col in enumerate(["#8d5524", "#222", "#f08c00", "#c9a227"]):
        L.append(f'<rect x="{mid - st + i * (2 * st - 3) / 3}" y="{y - 8}" width="3" height="16" fill="{col}"/>')
    s.text(mid, y + 18, label, size=12, fill="#495057", weight="bold", layer="top")
    return (x1, y), (x2, y)


def resistor_v(s, x, y1, y2, label="10 kΩ", label_side="right", layer="top"):
    mid = (y1 + y2) / 2
    L = getattr(s, layer)
    L.append(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="#ffffff" stroke-width="7"/>')
    L.append(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="#868e96" stroke-width="3"/>')
    L.append(f'<rect x="{x - 9}" y="{mid - 26}" width="18" height="52" rx="8" fill="#e9d8a6" stroke="#9c7a3c" stroke-width="1.5"/>')
    for i, col in enumerate(["#8d5524", "#222", "#f08c00", "#c9a227"]):
        L.append(f'<rect x="{x - 9}" y="{mid - 16 + i * 9}" width="18" height="4" fill="{col}"/>')
    if label_side == "right":
        s.text(x + 14, mid, label, size=12, fill="#495057", weight="bold", anchor="start", layer="top")
    else:
        s.text(x - 14, mid, label, size=12, fill="#495057", weight="bold", anchor="end", layer="top")
    return (x, y1), (x, y2)


ESP_LEFT = ["3V3", "3V3", "RST", "4", "5", "6", "7", "15", "16", "17", "18", "8", "3", "46", "9", "10", "11", "12", "13", "14", "5V", "GND"]
ESP_RIGHT = ["GND", "TX", "RX", "1", "2", "42", "41", "40", "39", "38", "37", "36", "35", "0", "45", "48", "47", "21", "20", "19", "GND", "GND"]


def esp32s3(s, x, y, w=210, pitch=28, highlight=None, gpio_prefix=True, notes=None):
    """Vývojový modul ESP32-S3 (DevKitC-1 rozložení, 2x22 pinů), anténa nahoře, USB-C dole."""
    highlight = highlight or {}
    h = 22 * pitch + 236
    pcb, edge = "#1b1f23", "#000"
    s.rect(x + 4, y + 5, w, h, "#000", rx=10, extra='fill-opacity="0.15"')
    s.rect(x, y, w, h, pcb, stroke=edge, rx=10, sw=2)
    # modul WROOM
    s.rect(x + 40, y + 12, w - 80, 150, "#c0c6cc", stroke="#6c757d", rx=4)
    s.rect(x + 40, y + 12, w - 80, 34, "#212529", rx=3)
    for i in range(5):
        s.raw(f'<path d="M {x + 52 + i * 22} {y + 40} v -20 h 11 v 20" fill="none" stroke="#c9a227" stroke-width="2.5"/>')
    s.text(x + w / 2, y + 80, "ESP32-S3", size=17, fill="#212529", weight="bold", layer="items")
    s.text(x + w / 2, y + 102, "WROOM-1", size=12, fill="#343a40", layer="items")
    s.text(x + w / 2, y + 122, "N16R8", size=12, fill="#343a40", layer="items")
    # RGB LED
    s.rect(x + w / 2 - 9, y + 200, 18, 18, "#f8f9fa", rx=3)
    if s.fs <= 1.0:  # při zvětšeném písmu by popisek zasahoval do řádku pinů
        s.text(x + w / 2, y + 230, "RGB LED (48)", size=10, fill="#adb5bd", layer="items")
    # USB-C
    for i, lab in enumerate(["COM", "USB"]):
        ux = x + 30 + i * (w - 90)
        s.rect(ux, y + h - 16, 30 + 0, 26, "#adb5bd", stroke="#495057", rx=7)
        s.text(ux + 15, y + h - 28, lab, size=11, fill="#adb5bd", weight="bold", layer="items")
    pins = {}
    y0 = y + 190 - 8
    for i, n in enumerate(ESP_LEFT):
        py = y0 + i * pitch
        lab = n if not n.isdigit() else (("GPIO" + n) if gpio_prefix else n)
        key = n if not n.isdigit() else "GPIO" + n
        if key in pins:
            key = key + "_b"
        pins["L:" + key] = s.pin(x + 12, py, lab, "left", size=12, highlight=highlight.get(key))
    for i, n in enumerate(ESP_RIGHT):
        py = y0 + i * pitch
        lab = n if not n.isdigit() else (("GPIO" + n) if gpio_prefix else n)
        key = n if not n.isdigit() else "GPIO" + n
        k = "R:" + key
        while k in pins:
            k += "_b"
        pins[k] = s.pin(x + w - 12, py, lab, "right", size=12, highlight=highlight.get(key))
    return pins, h


UNO_TOP = ["SCL", "SDA", "AREF", "GND", "D13", "D12", "D11", "D10", "D9", "D8", None, "D7", "D6", "D5", "D4", "D3", "D2", "D1", "D0"]
UNO_BOT = ["NC", "IOREF", "RST", "3V3", "5V", "GND", "GND", "VIN", None, "A0", "A1", "A2", "A3", "A4", "A5"]


def uno(s, x, y, w=640, h=380, pitch=26, highlight=None):
    highlight = highlight or {}
    pcb, edge = "#00878f", "#005c61"
    s.rect(x + 4, y + 5, w, h, "#000", rx=12, extra='fill-opacity="0.15"')
    s.rect(x, y, w, h, pcb, stroke=edge, rx=12, sw=2.5)
    # USB-B a jack vlevo
    s.rect(x - 26, y + 50, 70, 70, "#ced4da", stroke="#6c757d", rx=4)
    s.text(x + 9, y + 85, "USB", size=12, fill="#343a40", weight="bold", layer="items")
    s.rect(x - 20, y + h - 120, 64, 56, "#212529", rx=4)
    s.text(x + 12, y + h - 92, "DC", size=11, fill="#adb5bd", layer="items")
    # čip
    s.rect(x + w * 0.45, y + h * 0.48, w * 0.42, 54, "#212529", rx=3)
    s.text(x + w * 0.66, y + h * 0.48 + 27, "ATmega328P", size=13, fill="#adb5bd", layer="items")
    s.text(x + w * 0.38, y + h * 0.36, "Arduino UNO", size=26, fill="#ffffff", weight="bold", layer="items")
    pins = {}
    # horní lišta
    xs = x + 150
    cx = xs
    s.rect(xs - 14, y + 4, (len(UNO_TOP)) * pitch + 2, 26, "#212529", rx=3)
    for n in UNO_TOP:
        if n is None:
            cx += pitch * 0.6
            continue
        pins[n if n not in pins else n + "_b"] = s.pin(cx, y + 17, n, "top", size=11, highlight=highlight.get(n))
        cx += pitch
    # spodní lišta
    cx = x + 200
    s.rect(cx - 14, y + h - 30, (len(UNO_BOT)) * pitch + 2, 26, "#212529", rx=3)
    for n in UNO_BOT:
        if n is None:
            cx += pitch * 0.9
            continue
        key = n
        while key in pins:
            key += "_b"
        pins[key] = s.pin(cx, y + h - 17, n, "bottom", size=11, highlight=highlight.get(n))
        cx += pitch
    return pins
