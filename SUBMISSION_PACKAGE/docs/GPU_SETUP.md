# Enabling the RTX 4050 (6 GB) for Phase 2

## Current situation

`nvidia-smi` reports a working RTX 4050 and driver (CUDA 13.1), but the installed
PyTorch is `torch 2.15.0+cpu` — a **CPU-only build** (`torch.version.cuda is None`).
`torch.cuda.is_available()` is therefore `False`, and RecBole runs on CPU.

## Recommended approach: separate GPU virtual environment

Do **not** reinstall torch in the current environment — it already produces the
complete ML-100K deliverable and re-installing risks breaking it.

```powershell
# 1. create a clean venv
python -m venv .venv-gpu
.\.venv-gpu\Scripts\Activate.ps1

# 2. install CUDA-enabled torch first (cu121 wheel works with the 592.x driver)
python -m pip install --index-url https://download.pytorch.org/whl/cu121 torch torchvision

# 3. install the rest of the stack
python -m pip install -r requirements.txt
#   (pip will NOT replace the CUDA torch because the requirement is satisfied)

# 4. re-apply the RecBole compatibility patches in this venv
python apply_recbole_patches.py

# 5. verify
python -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"
```

## Code changes required (not yet applied)

Our runner scripts hard-code `"device": "cpu"`:

| File | Line to change |
|---|---|
| `recbole_tune.py` | `build_config()` → `cfg["device"] = "cuda" if torch.cuda.is_available() else "cpu"` |
| `debias_layer.py` | `build_config()` → same |
| `eval_checkpoint.py` | `cfgd["device"]` → same |
| `recbole_benchmark.py` | `config_dict["device"]` → same |

The CDR re-ranking and `rating_eval.py` are pure numpy and need no GPU changes.

## Expected speed-up

Sequential models (SASRec/BERT4Rec) dominated by matrix multiplies should train
several times faster on the 4050. LightGCN's sparse ops gain less. With 6 GB VRAM,
keep `train_batch_size=256` and `MAX_ITEM_LIST_LENGTH=50`; increase only after
watching `nvidia-smi` memory usage.

## What this unlocks for Phase 2

- 3-seed reruns of all deep models in reasonable time
- full 4-point hyperparameter grids
- ML-1M deep baselines (especially SASRec/LightGCN)
