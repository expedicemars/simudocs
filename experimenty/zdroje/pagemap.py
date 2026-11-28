import json, sys, fitz
pdf, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
import docx
d = docx.Document(src)
heads = [p.text for p in d.paragraphs if p.style.name in ("Heading 2","Heading 3","Heading 4")]
pages = [pg.get_text() for pg in fitz.open(pdf)]
m = {}; start = 2
for h in heads:
    for i in range(start, len(pages)):
        if any(line.strip() == h.strip() for line in pages[i].splitlines()):
            m[h] = i; start = i; break
json.dump(m, open(out, "w"), ensure_ascii=False, indent=1)
print(len(heads), "nadpisů, chybí:", [h for h in heads if h not in m])
