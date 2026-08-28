$ErrorActionPreference = "Stop"
if (-not (Get-Command py -ErrorAction SilentlyContinue)) { throw "Python launcher (py) not found." }
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -U pip
& .\.venv\Scripts\pip.exe install -e ".[tts,korean,qc,api]"
Write-Host "Installed. Run: .\.venv\Scripts\qwen3-korean-guard.exe doctor"
