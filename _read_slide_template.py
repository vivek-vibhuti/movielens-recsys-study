from pptx import Presentation
p = Presentation(r"C:\Users\vivek vibhuti\Downloads\How to prepare slides.pptx")
out = []
out.append(f"slides: {len(p.slides)} size: {p.slide_width} x {p.slide_height}")
for i, s in enumerate(p.slides, 1):
    out.append(f"\n=== SLIDE {i} ===")
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip():
            out.append(f"[{sh.shape_type}] {sh.text_frame.text.strip()}")
        elif sh.has_table:
            out.append("[TABLE]")
            for r in sh.table.rows:
                out.append(" | ".join(c.text.strip() for c in r.cells))
open("_slide_template.txt", "w", encoding="utf-8").write("\n".join(out))
print("written", len(out), "lines")
