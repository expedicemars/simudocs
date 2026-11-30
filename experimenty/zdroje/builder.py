"""Sestavení návodu (DOCX) ze šablony Expedice Mars a seznamu bloků obsahu."""
import copy
import re

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NBSP_RE = re.compile(r"(?<=[\s(„])([vVsSkKzZaAiIoOuU])\s")


def nbsp(t):
    return NBSP_RE.sub(lambda m: m.group(1) + "\u00a0", t)


def add_runs(p, text, base_bold=False, italic=False, size=None):
    """Text s jednoduchým **tučným** zvýrazněním."""
    parts = re.split(r"(\*\*.+?\*\*)", nbsp(text))
    for part in parts:
        if not part:
            continue
        bold = base_bold
        if part.startswith("**") and part.endswith("**"):
            part = part[2:-2]
            bold = True
        r = p.add_run(part)
        r.bold = bold
        r.italic = italic
        if size:
            r.font.size = Pt(size)
    return p


def set_cell_bg(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def table_borders(tbl):
    tblPr = tbl._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "6")
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), "808080")
        b.append(e)
    tblPr.append(b)


class Doc:
    def __init__(self, template, cover_title):
        self.d = docx.Document(template)
        body = self.d.element.body
        children = list(body.iterchildren())
        self.sectPr = children[-1] if children[-1].tag == qn("w:sectPr") else None
        # ponecháme jen titulní stranu (první sdt)
        for el in children[1:]:
            if el is not self.sectPr:
                body.remove(el)
        cover = children[0]
        for t in (cover.iter(qn("w:t")) if cover_title else []):
            if t.text and "zavlažovací" in t.text:
                t.text = cover_title
            elif t.text and t.text.strip() in ("Automatické", "zařízení"):
                t.text = ""
        self.body = body
        self.toc_entries = []   # (level, text)
        self.fig_no = 0

    # --- pomocné ---
    def _p(self, style=None):
        p = self.d.add_paragraph(style=style)
        return p

    def page_break(self):
        p = self._p()
        p.add_run().add_break(WD_BREAK.PAGE)

    def toc(self, page_map=None):
        """Obsah jako pole TOC s předvyplněnými položkami (lze aktualizovat ve Wordu klávesou F9)."""
        h = self._p("TOC Heading")
        h.add_run("Obsah")
        self._toc_anchor = h
        self._toc_page_map = page_map or {}

    def _fill_toc(self):
        entries = self.toc_entries
        anchor = self._toc_anchor
        style_for = {1: "toc 1", 2: "toc 2", 3: "toc 3"}
        sec = self.d.sections[0]
        width = sec.page_width - sec.left_margin - sec.right_margin
        prev = anchor
        paras = []
        for i, (lvl, text) in enumerate(entries):
            p = self.d.add_paragraph(style=style_for[lvl])
            p.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(2 if lvl > 1 else 4)
            p.paragraph_format.line_spacing = 1.0
            if i == 0:
                r = p.add_run()
                fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "begin")
                r._r.append(fc)
                r2 = p.add_run()
                it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = ' TOC \\o "2-4" \\h \\z \\u '
                r2._r.append(it)
                r3 = p.add_run()
                fc2 = OxmlElement("w:fldChar"); fc2.set(qn("w:fldCharType"), "separate")
                r3._r.append(fc2)
            p.add_run(text)
            p.add_run("\t" + str(self._toc_page_map.get(text, "00")))
            paras.append(p)
        last = paras[-1]
        r = last.add_run()
        fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "end")
        r._r.append(fc)
        # přesunout za kotvu
        for p in paras:
            prev._p.addnext(p._p)
            prev = p
        # zalomení stránky za obsahem
        pb = self.d.add_paragraph()
        pb.add_run().add_break(WD_BREAK.PAGE)
        prev._p.addnext(pb._p)

    # --- obsah ---
    def h(self, level, text, new_page=False):
        style = {1: "Heading 2", 2: "Heading 3", 3: "Heading 4"}[level]
        p = self._p(style)
        p.add_run(text)
        if new_page:
            p.paragraph_format.page_break_before = True
        p.paragraph_format.keep_with_next = True
        self.toc_entries.append((level, text))
        return p

    def para(self, text, align_justify=True, italic=False, indent=False):
        p = self._p()
        add_runs(p, text, italic=italic)
        if align_justify:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        return p

    def note(self, text, color="C00000"):
        """Zvýrazněné upozornění v rámečku (tabulka 1x1)."""
        t = self.d.add_table(rows=1, cols=1)
        table_borders(t)
        c = t.cell(0, 0)
        trPr = t.rows[0]._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit"); trPr.append(cs)
        set_cell_bg(c, "FFF4E5")
        p = c.paragraphs[0]
        add_runs(p, text)
        for r in p.runs:
            r.font.color.rgb = RGBColor.from_string(color) if r.bold else None
        self._p()

    def bullets(self, items, numbered=False):
        for i, it in enumerate(items, 1):
            p = self._p("List Paragraph")
            pf = p.paragraph_format
            pf.left_indent = Cm(0.9)
            pf.first_line_indent = Cm(-0.5)
            pf.space_after = Pt(3)
            prefix = f"{i}.\t" if numbered else "•\t"
            pf.tab_stops.add_tab_stop(Cm(0.9))
            p.add_run(prefix)
            add_runs(p, it)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    def figure(self, path, caption, width_cm=15.5):
        self.fig_no += 1
        p = self._p()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(path, width=Cm(width_cm))
        c = self._p("Caption")
        r = c.add_run(f"Obr. {self.fig_no}: ")
        r.bold = True
        add_runs(c, caption)
        return self.fig_no

    def figure_multi(self, paths, caption, width_cm=7.5):
        """Více obrázků vedle sebe s jedním popiskem."""
        self.fig_no += 1
        p = self._p()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        for i, path in enumerate(paths):
            if i:
                p.add_run("   ")
            p.add_run().add_picture(path, width=Cm(width_cm))
        c = self._p("Caption")
        r = c.add_run(f"Obr. {self.fig_no}: ")
        r.bold = True
        add_runs(c, caption)
        return self.fig_no

    def table(self, header, rows, widths=None, center=True, header_bg="D9D9D9", font=10, left=False):
        t = self.d.add_table(rows=1 + len(rows), cols=len(header))
        table_borders(t)
        if center:
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for j, hd in enumerate(header):
            cell = t.cell(0, j)
            set_cell_bg(cell, header_bg)
            p = cell.paragraphs[0]
            add_runs(p, hd, base_bold=True, size=font)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for i, row in enumerate(rows, 1):
            for j, val in enumerate(row):
                p = t.cell(i, j).paragraphs[0]
                add_runs(p, str(val), size=font)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if len(str(val)) < 14 and not left else WD_ALIGN_PARAGRAPH.LEFT
        for row in t.rows:
            for cell in row.cells:
                for cp in cell.paragraphs:
                    cp.paragraph_format.space_before = Pt(1)
                    cp.paragraph_format.space_after = Pt(1)
                    cp.paragraph_format.line_spacing = 1.0
                    cp.paragraph_format.keep_with_next = True
        if widths:
            for row in t.rows:
                for j, w in enumerate(widths):
                    row.cells[j].width = Cm(w)
        return t

    def table_caption(self, caption):
        self.tab_no = getattr(self, "tab_no", 0) + 1
        c = self._p("Caption")
        r = c.add_run(f"Tab. {self.tab_no}: ")
        r.bold = True
        add_runs(c, caption)
        return self.tab_no

    def spacer(self):
        self._p()

    def save(self, path):
        self._fill_toc()
        if self.sectPr is not None:
            self.body.remove(self.sectPr)
            self.body.append(self.sectPr)
        self.d.save(path)
