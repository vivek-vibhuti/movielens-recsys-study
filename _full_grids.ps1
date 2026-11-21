$ErrorActionPreference = "Continue"
Set-Location "C:\Users\vivek vibhuti\Downloads\recommendation"
$env:RECSYS_THREADS = "6"
$py = ".\.venv-gpu\Scripts\python.exe"

Write-Output "=== Full 4-point grid: LightGCN (ML-100K) ==="
& $py -u recbole_tune.py --dataset ml100k --model LightGCN `
    --search-epochs 25 --search-patience 6 --final-epochs 60 --final-patience 15 `
    --out tuning_ml100k_LightGCN_full.json *> grid_lg_full.log
Write-Output "LightGCN exit=$LASTEXITCODE"

Write-Output "=== Full 4-point grid: SASRec (ML-100K) ==="
& $py -u recbole_tune.py --dataset ml100k --model SASRec `
    --search-epochs 20 --search-patience 5 --final-epochs 60 --final-patience 12 `
    --max-len 50 --out tuning_ml100k_SASRec_full.json *> grid_sas_full.log
Write-Output "SASRec exit=$LASTEXITCODE"

Write-Output "=== Full 4-point grid: BERT4Rec (ML-100K) ==="
& $py -u recbole_tune.py --dataset ml100k --model BERT4Rec `
    --search-epochs 20 --search-patience 5 --final-epochs 60 --final-patience 12 `
    --max-len 50 --out tuning_ml100k_BERT4Rec_full.json *> grid_bert_full.log
Write-Output "BERT4Rec exit=$LASTEXITCODE"
Write-Output "=== ALL GRIDS DONE ==="
