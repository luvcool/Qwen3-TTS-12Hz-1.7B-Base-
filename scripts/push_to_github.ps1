$ErrorActionPreference = "Stop"
$Repo = "https://github.com/luvcool/Qwen3-TTS-12Hz-1.7B-Base-.git"
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw "git not found" }
if (-not (Test-Path ".git")) { git init }
git branch -M main
git add .
if (-not (git diff --cached --quiet)) { git commit -m "feat: release Korean Drama Guard v1.0" }
$hasOrigin = git remote 2>$null | Select-String '^origin$'
if ($hasOrigin) { git remote set-url origin $Repo } else { git remote add origin $Repo }
git push -u origin main
