from pptx import Presentation
p = Presentation(r"C:\Users\vivek vibhuti\Downloads\Group10_Movie_Recommendation_Research_Presentation.pptx")
out = [f"slides: {len(p.slides)}"]
for i, s in enumerate(p.slides, 1):
    out.append(f"\n=== SLIDE {i} ===")
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip():
            out.append(sh.text_frame.text.strip())
        elif sh.has_table:
            out.append("[TABLE]")
            for r in sh.table.rows:
                out.append(" | ".join(c.text.strip() for c in r.cells))
open("_group_ppt.txt", "w", encoding="utf-8").write("\n".join(out))
print("written", len(out), "lines")
