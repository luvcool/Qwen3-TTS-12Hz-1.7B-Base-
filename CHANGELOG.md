# Changelog

## 1.0.0 - 2026-08-28

### v0.1 Korean Guard Core
- Layered pronunciation dictionaries
- Korean number/counter normalization
- Optional North-Korean spelling normalization (off by default)
- Optional g2pK expected-pronunciation oracle
- Qwen3-TTS Base adapter

### v0.2 Candidate Engine
- Deterministic multi-candidate seeds
- ASR-based CER/WER checks
- Tail-cut detection
- Weighted candidate ranking

### v0.3 Character Voice Guard
- Character reference-bank manifest
- Optional SpeechBrain speaker similarity
- Speaker-drift failure category

### v0.4 Emotion Engine
- Numeric emotion schema: intensity/control/secondary/crying
- Emotion clamping
- Reference selection by emotion/intensity/control

### v0.5 Drama Emotion Engine
- Previous-line transition guard
- Emotion escalation limiting
- Lower-intensity retry path for overdrive

### v0.6 Production QC
- RMS/peak/clipping/silence checks
- Lightweight pitch sanity estimate
- Duration plausibility
- Machine-readable QC report

### v1.0 Production Harness
- Smart retry policies
- TTS LOCK / BEST_EFFORT status
- CLI (`doctor`, `prepare`, `synthesize`)
- FastAPI `/health` and `/prepare`
- Windows setup scripts
- Regression/unit test suite
