"""Convert a recommendation-systems report Markdown into a print-ready HTML file.

Usage:
    python md2html.py                       # the research report (default)
    python md2html.py recsys_deep_eval_report.md
"""
import pathlib
import sys
import markdown

BASE = pathlib.Path(__file__).resolve().parent
name = sys.argv[1] if len(sys.argv) > 1 else "Recommendation_Systems_Conference_Research_Report.md"
src = BASE / name
out = src.with_suffix(".html")

text = src.read_text(encoding="utf-8")

body = markdown.markdown(
    text,
    extensions=["tables", "fenced_code", "sane_lists", "attr_list", "md_in_html", "toc"],
    extension_configs={"toc": {"title": None}},
)

css = """
@page { size: A4; margin: 18mm 15mm 18mm 15mm; }
* { box-sizing: border-box; }
body {
  font-family: "Segoe UI", Calibri, "Helvetica Neue", Arial, sans-serif;
  font-size: 10.5pt; line-height: 1.5; color: #1a1a1a; margin: 0;
}
h1 {
  font-size: 21pt; color: #0b3d66; margin: 0 0 10px 0;
  border-bottom: 3px solid #0b5cad; padding-bottom: 8px;
  page-break-before: always;
}
h1:first-of-type { page-break-before: avoid; }
h2 {
  font-size: 15pt; color: #0b5cad; margin: 20px 0 8px 0;
  border-bottom: 1px solid #cfe0f0; padding-bottom: 4px;
  page-break-after: avoid;
}
h3 { font-size: 12.5pt; color: #14507f; margin: 14px 0 6px 0; page-break-after: avoid; }
h4 { font-size: 11pt; color: #333; margin: 10px 0 4px 0; page-break-after: avoid; }
p { margin: 6px 0; text-align: justify; }
ul, ol { margin: 6px 0 6px 0; padding-left: 24px; }
li { margin: 2px 0; }
strong { color: #0b3d66; }
a { color: #0b5cad; text-decoration: none; word-break: break-word; }
hr { border: none; border-top: 1px solid #ddd; margin: 16px 0; }
blockquote {
  margin: 10px 0; padding: 8px 14px; border-left: 4px solid #0b5cad;
  background: #f3f8fc; color: #333;
}
table {
  border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 8.8pt;
  page-break-inside: auto;
}
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th, td { border: 1px solid #c9d6e2; padding: 4px 6px; text-align: left; vertical-align: top; }
th { background: #e8f1f9; color: #0b3d66; font-weight: 600; }
tbody tr:nth-child(even) { background: #f7fafd; }
pre {
  background: #f5f6f8; border: 1px solid #d9dee4; border-radius: 3px;
  padding: 8px 10px; font-size: 8.3pt; line-height: 1.35;
  white-space: pre-wrap; word-wrap: break-word; page-break-inside: avoid;
}
code {
  font-family: Consolas, "Courier New", monospace; font-size: 9pt;
  background: #eef2f6; padding: 1px 3px; border-radius: 2px;
}
pre code { background: transparent; padding: 0; font-size: 8.3pt; }
img { max-width: 100%; }
"""

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{src.stem}</title>
<style>{css}</style>
</head>
<body>
{body}
</body>
</html>
"""

out.write_text(html, encoding="utf-8")
print(f"HTML written: {out} ({out.stat().st_size} bytes)")
