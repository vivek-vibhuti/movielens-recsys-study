$ErrorActionPreference = "Continue"
Set-Location "C:\Users\vivek vibhuti\Downloads\recommendation"
$env:RECSYS_THREADS = "4"
foreach ($m in "SASRec", "BERT4Rec", "LightGCN") {
    Write-Output "=== debias $m (full-grid scores) ==="
    & python -u debias_layer.py --dataset ml100k --model $m --operators cdr,addpen,expo --n-boot 1000 *> "redebias_$m.log"
    Write-Output "$m exit=$LASTEXITCODE"
    Get-Content "redebias_$m.log" -Tail 5
}
