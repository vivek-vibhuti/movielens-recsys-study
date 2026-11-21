$ErrorActionPreference = "Continue"
Set-Location "C:\Users\vivek vibhuti\Downloads\recommendation"
$env:RECSYS_THREADS = "6"
$py = ".\.venv-gpu\Scripts\python.exe"

Write-Output "=== ML-1M LightGCN (3 seeds, 40 epochs) ==="
& $py -u run_multiseed.py --dataset ml1m --models LightGCN --seeds 2026,2027,2028 --epochs 40 --patience 10 --out multiseed_ml1m_lightgcn *> ml1m_lightgcn.log
Write-Output "LightGCN exit=$LASTEXITCODE"

Write-Output "=== ML-1M SASRec (3 seeds, 25 epochs) ==="
& $py -u run_multiseed.py --dataset ml1m --models SASRec --seeds 2026,2027,2028 --epochs 25 --patience 6 --max-len 50 --out multiseed_ml1m_sasrec *> ml1m_sasrec.log
Write-Output "SASRec exit=$LASTEXITCODE"
Write-Output "=== DONE ==="
