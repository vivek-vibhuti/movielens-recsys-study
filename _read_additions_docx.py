from docx import Document
p = r"C:\Users\vivek vibhuti\Downloads\Movie recommendation possible things to add.docx"
d = Document(p)
out = [f"paragraphs: {len(d.paragraphs)} tables: {len(d.tables)}"]
for i, para in enumerate(d.paragraphs):
    t = para.text.strip()
    if t:
        out.append(f"{i} | {para.style.name} | {t}")
for ti, tbl in enumerate(d.tables):
    out.append(f"--- TABLE {ti} ---")
    for r in tbl.rows:
        out.append(" | ".join(c.text.strip().replace("\n", " / ") for c in r.cells))
open("_additions_docx.txt", "w", encoding="utf-8").write("\n".join(out))
print("written", len(out), "lines")
