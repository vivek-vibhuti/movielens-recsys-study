import sys
from docx import Document
d = Document(r'C:\Users\vivek vibhuti\Desktop\7thsem\DAMPA\Movie recommendation.docx')
out = []
out.append(f"paragraphs: {len(d.paragraphs)} tables: {len(d.tables)}")
for i, p in enumerate(d.paragraphs):
    t = p.text.strip()
    if t:
        out.append(f"{i} | {p.style.name} | {t}")
for ti, tbl in enumerate(d.tables):
    out.append(f"--- TABLE {ti} ---")
    for r in tbl.rows:
        out.append(" | ".join(c.text.strip().replace("\n", " / ") for c in r.cells))
open("_dampa_format.txt", "w", encoding="utf-8").write("\n".join(out))
print("written", len(out), "lines")
