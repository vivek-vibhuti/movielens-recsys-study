from pathlib import Path
src = Path("IEEE_Paper/ieee_paper_final.tex")
dst = Path("IEEE_Paper/ieee_paper_bibtex.tex")
s = src.read_text(encoding="utf-8")
start = s.index("\\begin{thebibliography}{99}")
end = s.index("\\end{thebibliography}") + len("\\end{thebibliography}")
new = ("% ============================================================\n"
       "% REFERENCES (BibTeX: entries live in references.bib)\n"
       "% Compile order: pdflatex -> bibtex -> pdflatex -> pdflatex\n"
       "% ============================================================\n"
       "\\bibliographystyle{IEEEtran}\n"
       "\\bibliography{references}")
s = s[:start] + new + s[end:]
dst.write_text(s, encoding="utf-8")
print("written", dst, "braces:", s.count("{") - s.count("}"))
