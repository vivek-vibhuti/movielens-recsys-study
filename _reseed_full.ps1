$ErrorActionPreference = "Continue"
Set-Location "C:\Users\vivek vibhuti\Downloads\recommendation"
$env:RECSYS_THREADS = "6"
$py = ".\.venv-gpu\Scripts\python.exe"
foreach ($model in "SASRec", "BERT4Rec") {
    $cfg = if ($model -eq "SASRec") { "_cfg_sas_full.json" } else { "_cfg_bert_full.json" }
    foreach ($s in 2026, 2027, 2028) {
        $out = "seed_ml100k_${model}_full_s$s.json"
        Write-Output "=== $model seed $s (full-grid config) ==="
        & $py -u tune_seed.py --dataset ml100k --model $model --seed $s `
            --epochs 40 --patience 10 --max-len 50 --config-file $cfg --out $out *> "reseed_${model}_$s.log"
        Write-Output "$model seed $s exit=$LASTEXITCODE"
    }
}
Write-Output "=== RESEED FULL DONE ==="
