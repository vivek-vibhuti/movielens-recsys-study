$ErrorActionPreference = "Continue"
Set-Location "C:\Users\vivek vibhuti\Downloads\recommendation"
$env:RECSYS_THREADS = "6"
$py = ".\.venv-gpu\Scripts\python.exe"
$jobs = @(
    @("LightGCN", "checkpoints\LightGCN-Nov-21-2026_11-30-41.pth"),
    @("SASRec",   "checkpoints\SASRec-Nov-21-2026_14-40-28.pth"),
    @("BERT4Rec", "checkpoints\BERT4Rec-Nov-21-2026_15-11-39.pth")
)
foreach ($j in $jobs) {
    $m = $j[0]; $ck = $j[1]
    Write-Output "=== $m validation scores ==="
    & $py -u extract_valid_scores.py --model $m --checkpoint $ck *> "extract_valid_$m.log"
    Write-Output "$m exit=$LASTEXITCODE"
    Get-Content "extract_valid_$m.log" -Tail 2
}
