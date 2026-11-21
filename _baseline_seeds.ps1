$ErrorActionPreference = "Continue"
Set-Location "C:\Users\vivek vibhuti\Downloads\recommendation"
$py = "python"
foreach ($s in 2026, 2027, 2028) {
    Write-Output "=== baselines seed $s ==="
    & $py -u recsys_eval.py --datasets 100k --min-rating 4 --seed $s --out-suffix "_s$s" *> "baseline_s$s.log"
    Write-Output "seed $s exit=$LASTEXITCODE"
}
Write-Output "=== BASELINE SEEDS DONE ==="
