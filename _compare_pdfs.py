import pypdf, re
for name in ["Comparative_Analysis_Movie_Recommendation_Complete_Report.pdf",
             "Project_Explanation_15_Pages.pdf"]:
    r = pypdf.PdfReader(name)
    txt = "\n".join(p.extract_text() or "" for p in r.pages)
    open(name.replace(".pdf", "_text.txt"), "w", encoding="utf-8").write(txt)
    print("===", name, "pages", len(r.pages), "chars", len(txt))
    lines = [l.strip() for l in txt.splitlines() if l.strip()]
    for l in lines:
        if re.match(r'^(\d+\.\s|Table \d|Figure \d|##|What I have done|Status at a glance|Honest novelty)', l):
            print(" ", l[:100])
