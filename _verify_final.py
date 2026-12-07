import pypdf
t = "\n".join(p.extract_text() or "" for p in pypdf.PdfReader("Merged_Project_Report.pdf").pages)
checks = {
 "system architecture diagram": "system architecture" in t.lower(),
 "explicit objectives": "objectives" in t.lower(),
 "literature review table": "literature review" in t.lower(),
 "research gap + contribution": "research gap" in t.lower(),
 "methodology flowchart": "methodology flowchart" in t.lower(),
 "streamlit UI": "streamlit" in t.lower(),
 "cold-start users/movies": "cold-start" in t.lower(),
 "diversity / ILD": "intra-list diversity" in t.lower() or "ild" in t.lower(),
 "genre analysis": "genre" in t.lower(),
 "computational efficiency": "training time" in t.lower(),
 "final comparison table": "final comparison" in t.lower() or "template-required" in t.lower(),
 "literal Metrics column in lit table": "Metrics" in t and "Neural CF" in t,
 "inference time / parameters columns": "Inference Time" in t and "Parameters" in t,
}
for k, v in checks.items():
    print(("OK  " if v else "MISS"), k)
