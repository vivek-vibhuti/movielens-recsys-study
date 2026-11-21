param([int]$Seed = 2026)
$ErrorActionPreference = "Continue"
Set-Location "C:\Users\vivek vibhuti\Downloads\recommendation"
$env:RECSYS_THREADS = "6"
$py = ".\.venv-gpu\Scripts\python.exe"
$cfg = "_cfg_sas.json"
$resume = "_ck\sas_s$Seed`_resume.pth"
$best = "_ck\sas_s$Seed`_best.pth"
$out = "seed_ml1m_SASRec_s$Seed.json"
for ($end = 5; $end -le 25; $end += 5) {
    $final = ($end -eq 25)
    $args = @("-u", "chunk_seed.py", "--dataset", "ml1m", "--model", "SASRec",
              "--seed", "$Seed", "--chunk-end", "$end", "--batch-size", "256",
              "--max-len", "20", "--config-file", $cfg,
              "--resume", $resume, "--best", $best, "--out", $out)
    if ($final) { $args += "--final" }
    & $py @args *> "ml1m_sas_s$Seed`_chunk$end.log"
    Write-Output "seed $Seed chunk $end exit=$LASTEXITCODE"
}
