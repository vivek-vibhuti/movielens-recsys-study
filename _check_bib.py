import re
tex = open('IEEE_Paper/ieee_paper.tex', encoding='utf-8').read()
bib = open('IEEE_Paper/references.bib', encoding='utf-8').read()
cited = set()
for m in re.findall(r'\\cite\{([^}]*)\}', tex):
    cited |= {c.strip() for c in m.split(',')}
defined = set(re.findall(r'@inproceedings\{(\w+),', bib))
print('cited:', len(cited), sorted(cited))
print('defined:', len(defined))
print('missing:', sorted(cited - defined))
print('unused:', sorted(defined - cited))
