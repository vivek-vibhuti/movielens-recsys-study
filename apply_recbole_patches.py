"""
Idempotently apply the five RecBole 1.2.1 compatibility patches described in
RECBOLE_PATCHES.md to any RecBole installation.

Usage:
    python apply_recbole_patches.py                 # auto-detect site-packages
    python apply_recbole_patches.py --root <path>   # explicit recbole package dir

Safe to run repeatedly: each patch checks for a marker before editing.
The sixth compatibility fix (torch.load weights_only=False) lives in our own
scripts (recbole_benchmark.py, recbole_tune.py, debias_layer.py,
eval_checkpoint.py) and needs no patching here.
"""
import argparse
import pathlib
import sys

MARK = "RECSYS-PATCH"


def edit(path, transform, label):
    p = pathlib.Path(path)
    if not p.exists():
        print(f"  SKIP {label}: file not found ({p})")
        return False
    txt = p.read_text(encoding="utf-8")
    new = transform(txt)
    if new == txt:
        print(f"  OK   {label}: already applied or not needed")
        return False
    p.write_text(new, encoding="utf-8")
    print(f"  PATCH {label}: {p}")
    return True


def patch_numpy_aliases(txt):
    if "_aliases = {" in txt and "for alias, target in _aliases.items()" in txt:
        return txt
    old = ("        import numpy as np\n\n"
           "        np.bool = np.bool_\n"
           "        np.int = np.int_\n"
           "        np.float = np.float_\n"
           "        np.complex = np.complex_\n"
           "        np.object = np.object_\n"
           "        np.str = np.str_\n"
           "        np.long = np.int_\n"
           "        np.unicode = np.unicode_")
    new = '''        import numpy as np

        # RECSYS-PATCH: NumPy 2.x removed legacy scalar aliases.
        _aliases = {
            "bool": "bool_", "int": "int_", "float": "float64",
            "complex": "complex128", "object": "object_",
            "str": "str_", "long": "int_", "unicode": "str_",
        }
        for alias, target in _aliases.items():
            if not hasattr(np, alias) and hasattr(np, target):
                setattr(np, alias, getattr(np, target))'''
    if old not in txt:
        return txt
    return txt.replace(old, new)


NUMPY_HELPERS = '''# RECSYS-PATCH: sklearn blocked on this machine; numpy equivalents.
def auc(x, y):
    x = np.asarray(x, dtype=np.float64); y = np.asarray(y, dtype=np.float64)
    order = np.argsort(x); x, y = x[order], y[order]
    trapz = getattr(np, "trapezoid", None) or np.trapz
    return float(trapz(y, x))


def mae(trues, preds):
    return float(np.mean(np.abs(np.asarray(trues, dtype=np.float64) - np.asarray(preds, dtype=np.float64))))


def mse(trues, preds):
    return float(np.mean((np.asarray(trues, dtype=np.float64) - np.asarray(preds, dtype=np.float64)) ** 2))
'''


def patch_metrics(txt):
    if "RECSYS-PATCH: sklearn blocked" in txt:
        return txt
    lines = txt.splitlines(keepends=True)
    block = ("# RECSYS-PATCH: sklearn blocked on this machine; numpy equivalents.\n" +
             NUMPY_HELPERS +
             "_auc, _mae, _mse = auc, mae, mse\n\n")
    out, replaced = [], False
    for line in lines:
        s = line.strip()
        if (s.startswith("from sklearn.metrics import") or
                s.startswith("from sklearn import metrics")):
            out.append(block)
            replaced = True
        else:
            out.append(line)
    return "".join(out) if replaced else txt


def patch_collector(txt):
    if "RECSYS-PATCH: only tensors live on a device" in txt:
        return txt
    lines = txt.splitlines(keepends=True)
    out = []
    for line in lines:
        if line.strip() == "self.data_struct._data_dict[key] = self.data_struct._data_dict[key].cpu()":
            ind = line[:len(line) - len(line.lstrip())]
            out.append(f"{ind}# RECSYS-PATCH: only tensors live on a device\n")
            out.append(f"{ind}if isinstance(self.data_struct._data_dict[key], torch.Tensor):\n")
            out.append(f"{ind}    self.data_struct._data_dict[key] = self.data_struct._data_dict[key].cpu()\n")
        else:
            out.append(line)
    return "".join(out)


def patch_dok(txt):
    if "RECSYS-PATCH: scipy >= 1.12" in txt:
        return txt
    lines = txt.splitlines(keepends=True)
    out = []
    changed = False
    for line in lines:
        if line.strip() == "A._update(data_dict)":
            ind = line[:len(line) - len(line.lstrip())]
            out.append(f"{ind}try:\n")
            out.append(f"{ind}    A._update(data_dict)\n")
            out.append(f"{ind}except AttributeError:\n")
            out.append(f"{ind}    # RECSYS-PATCH: scipy >= 1.12 removed dok_matrix._update\n")
            out.append(f"{ind}    for (r, c), v in data_dict.items():\n")
            out.append(f"{ind}        A[r, c] = v\n")
            changed = True
        else:
            out.append(line)
    return "".join(out) if changed else txt


def patch_optional_sklearn(txt):
    lines = txt.splitlines(keepends=True)
    out = []
    for idx, line in enumerate(lines):
        s = line.strip()
        if s.startswith("from sklearn") or s.startswith("import sklearn"):
            indent_len = len(line) - len(line.lstrip())
            already_wrapped = False
            for prev_line in lines[max(0, idx - 4):idx]:
                ps = prev_line.strip()
                if ps.startswith("try:"):
                    prev_indent = len(prev_line) - len(prev_line.lstrip())
                    if prev_indent < indent_len:
                        already_wrapped = True
            if already_wrapped:
                out.append(line)          # already inside a try/except
                continue
            indent = line[:len(line) - len(line.lstrip())]
            name = s.split()[1].split(".")[0]
            out.append(f"{indent}try:  # RECSYS-PATCH: sklearn optional\n")
            out.append(f"{indent}    {s}\n")
            out.append(f"{indent}except Exception:  # model not used in this study\n")
            out.append(f"{indent}    {name} = None\n")
        else:
            out.append(line)
    return "".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=None,
                    help="path to the recbole package dir; auto-detected if omitted")
    args = ap.parse_args()

    if args.root:
        root = pathlib.Path(args.root)
    else:
        try:
            import recbole
            root = pathlib.Path(recbole.__file__).resolve().parent
        except ImportError as e:
            sys.exit(f"RecBole not importable: {e}")

    print(f"RecBole root: {root}")
    edit(root / "config" / "configurator.py", patch_numpy_aliases, "1. NumPy 2.x aliases")
    edit(root / "evaluator" / "metrics.py", patch_metrics, "2. sklearn -> numpy metrics")
    edit(root / "evaluator" / "collector.py", patch_collector, "4. collector tensor guard")
    for rel in (
        "model/general_recommender/nceplrec.py",
        "model/general_recommender/slimelastic.py",
    ):
        edit(root / rel, patch_optional_sklearn, "3. optional sklearn")
    for rel in (
        "model/general_recommender/lightgcn.py",
        "model/general_recommender/ngcf.py",
        "model/general_recommender/gcmc.py",
        "model/general_recommender/ncl.py",
        "model/general_recommender/spectralcf.py",
        "model/knowledge_aware_recommender/kgin.py",
        "model/knowledge_aware_recommender/mcclk.py",
    ):
        edit(root / rel, patch_dok, "5. dok_matrix._update fallback")
    print("\nDone. Patch 6 (torch.load shim) is handled in our own scripts.")


if __name__ == "__main__":
    main()
