import re
from pathlib import Path
p = Path("make_final22.py")
s = p.read_text(encoding="utf-8")

# Merge the Datasets and Algorithms pages into one
start = s.index(' dict(title="8. Datasets and Preprocessing"')
end = s.index(' dict(title="10. Evaluation Metrics"', start)
new = ''' dict(title="8. Datasets and Algorithms", subtitle="MovieLens data and all nine recommendation approaches",
      paras=["The 100K dataset is the headline dataset; 1M is a secondary check. We keep ratings >= 4 for ranking and all ratings 1-5 for the rating-prediction track. The five required algorithms are implemented from scratch, ALS is the standard implicit baseline, and three deep models use RecBole 1.2.1."],
      tables=[(["Dataset","Raw ratings","Ratings >= 4","Users","Items"],[
        ["ML-100K","100,000","55,375","942","1,447"],
        ["ML-1M","1,000,209","575,281","6,038","3,700"]]),
              (["Algorithm","Family","Description"],[
        ["Popularity","baseline","globally most-watched movies"],
        ["User-KNN","neighbourhood","similar users' liked movies"],
        ["Item-KNN","neighbourhood","movies similar to those liked"],
        ["SVD","matrix factorisation","PureSVD of the binary matrix"],
        ["Hybrid","combination","z-scored ItemKNN + SVD"],
        ["ALS","implicit MF","confidence-weighted factorisation"],
        ["SASRec","sequential deep","unidirectional self-attention"],
        ["BERT4Rec","sequential deep","bidirectional masked-item Transformer"],
        ["LightGCN","graph deep","bipartite graph convolution"]])],
      note="Preprocessing and the frozen split are identical for every model to keep the comparison fair."),

'''
s = s[:start] + new + s[end:]

# Renumber all numbered titles sequentially (1..21)
counter = [0]
def repl(m):
    counter[0] += 1
    return f'dict(title="{counter[0]}. '
s = re.sub(r'dict\(title="\d+\. ', repl, s)
p.write_text(s, encoding="utf-8")
print("renumbered", counter[0], "pages")
