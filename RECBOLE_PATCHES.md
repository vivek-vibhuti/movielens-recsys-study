# RecBole 1.2.1 environment patches

RecBole 1.2.1 was released before NumPy 2.x, SciPy 1.12 and PyTorch 2.6. On this
machine it also has to cope with an OS Application Control policy that blocks a
few compiled sklearn and matplotlib submodules.

Six changes were needed. **Five are edits inside `site-packages/recbole` and are
lost if RecBole is reinstalled**; the sixth is handled inside our own scripts so
it survives.

Python: 3.11.9 · torch: 2.15.0+cpu · numpy: 2.x · scipy: ≥ 1.12

---

## 1. NumPy 2.x scalar aliases
**File:** `recbole/config/configurator.py` → `compatibility_settings()`

NumPy 2.0 removed `np.bool`, `np.int`, `np.float`, `np.object`, `np.str`,
`np.long`, `np.unicode`. RecBole references them in several places.

```python
_aliases = {
    "bool": "bool_", "int": "int_", "float": "float64",
    "complex": "complex128", "object": "object_",
    "str": "str_", "long": "int_", "unicode": "str_",
}
for alias, target in _aliases.items():
    if not hasattr(np, alias) and hasattr(np, target):
        setattr(np, alias, getattr(np, target))
```

## 2. sklearn dependency in the evaluator
**File:** `recbole/evaluator/metrics.py`

The policy blocks `sklearn.metrics` compiled submodules, so the three sklearn
helpers RecBole imports are replaced with equivalent numpy implementations
(`_auc`, `_mae`, `_mse`) and the imports removed. Only ranking metrics are used
here, but the module must import cleanly.

## 3. sklearn imports made optional
**Files:** `recbole/model/general_recommender/nceplrec.py`,
`recbole/model/general_recommender/slimelastic.py`

Wrapped the `sklearn` imports in `try/except ImportError` so the model registry
imports. Neither model is used.

## 4. Evaluator assumes every collected value is a tensor
**File:** `recbole/evaluator/collector.py` → `get_data_struct()`

RecBole calls `.cpu()` on every entry of the collected dict, but
`data.num_items` and `data.count_items` are an `int` and a `dict`:

```
AttributeError: 'int' object has no attribute 'cpu'
```

Fixed by guarding the move:

```python
for key, value in self.data_struct._data_dict.items():
    if isinstance(value, torch.Tensor):
        self.data_struct._data_dict[key] = value.cpu()
```

## 5. SciPy removed the private `dok_matrix._update`
**Files:** `recbole/model/general_recommender/{lightgcn,ngcf,gcmc,ncl,spectralcf}.py`,
`recbole/model/knowledge_aware_recommender/{kgin,mcclk}.py`

All seven graph models build a sparse adjacency with
`A = sp.dok_matrix(...)` then `A._update(data_dict)`. `_update` was private and
is gone in SciPy ≥ 1.12:

```
AttributeError: 'dok_matrix' object has no attribute '_update'
```

Fallback added at each site (keeps `A` a DOK matrix, so downstream code is
unchanged):

```python
try:
    A._update(data_dict)
except AttributeError:
    # scipy >= 1.12 removed the private dok_matrix._update
    for (r, c), v in data_dict.items():
        A[r, c] = v
```

## 6. PyTorch ≥ 2.6 `torch.load(weights_only=True)`
**File:** none — handled in `recbole_benchmark.py`, `recbole_tune.py` and `debias_layer.py`

PyTorch 2.6 flipped the default, but RecBole checkpoints contain numpy scalars:

```
_pickle.UnpicklingError: Weights only load failed ...
Unsupported operand 149
```

Rather than patch `site-packages` again, our scripts shim `torch.load` at import
time:

```python
_orig_torch_load = torch.load
def _torch_load(*args, **kwargs):
    kwargs.setdefault("weights_only", False)
    return _orig_torch_load(*args, **kwargs)
torch.load = _torch_load
```

---

## Windows CPU threading (not a patch, but required)

MKL and OpenMP disagree if the thread count is set after `import torch`, and the
process can die with an access violation (`0xC0000005`) after a few hundred
training steps. The scripts therefore set the environment variables **before**
importing torch:

```python
for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(v, str(THREADS))
import torch
torch.set_num_threads(THREADS)
```

With 8 threads, SASRec trains at roughly 900 interactions/s on this CPU;
1 thread is ~3× slower and 14+ threads is slower still (thread thrashing).
