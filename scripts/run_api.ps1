$ErrorActionPreference = "Stop"
& .\.venv\Scripts\python.exe -m uvicorn qwen3_korean_guard.api.server:app --host 127.0.0.1 --port 8765
