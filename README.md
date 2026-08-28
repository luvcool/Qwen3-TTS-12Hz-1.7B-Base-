# Qwen3-TTS Korean Drama Guard

> **Don't just generate Korean speech. Ship the take that actually passed.**

**Qwen3-TTS Korean Drama Guard** is a Korean reliability layer for **Qwen3-TTS-12Hz-1.7B-Base voice cloning**. It is designed for AI short dramas, character dialogue, dubbing automation, and any pipeline where “a WAV file was produced” is not the same thing as “the line is usable.”

Most Qwen3-TTS wrappers stop here:

```text
Text -> TTS -> WAV
```

This project keeps going:

```text
Dialogue
  -> Korean normalization
  -> pronunciation dictionary
  -> expected-pronunciation oracle
  -> bounded emotion plan
  -> character emotion-reference selection
  -> Qwen3-TTS candidates x N
  -> ASR pronunciation QC
  -> tail-cut detection
  -> audio quality QC
  -> optional speaker-drift QC
  -> candidate ranking
  -> failure-specific retry
  -> TTS LOCK
```

## Why this exists

Qwen3-TTS Base is excellent at vivid voice cloning, but production Korean has failure modes that a one-shot wrapper does not solve: mixed English/acronyms, numbers and counters, proper names, occasional final-word truncation, stochastic candidate quality, voice drift, and emotion that is hard to control directly in the **Base** clone model.

This harness treats those as **engineering problems**, not prompt-writing problems.

### Not another “emotion prompt” wrapper

The official Base voice-clone path uses `generate_voice_clone()` and does **not** expose the CustomVoice `instruct` control path. Drama Guard does not pretend otherwise. Instead it uses a character **Emotion Reference Bank**, bounded numeric emotion state, multi-candidate generation, and post-generation QC.

### Korean-first, not Korean-added-later

The text layer separates four concepts:

```json
{
  "original_text": "H3 모델을 3개 테스트했어.",
  "normalized_text": "H3 모델을 세 개 테스트했어.",
  "tts_text": "에이치 쓰리 모델을 세 개 테스트했어.",
  "expected_pronunciation": "..."
}
```

That separation matters. The original script is preserved; pronunciation overrides are explicit; g2pK can act as a pronunciation oracle instead of destructively rewriting every sentence.

## What v1.0 includes

| Area | v1.0 |
|---|---|
| Qwen3-TTS Base voice clone backend | ✅ |
| Korean Unicode/text normalization | ✅ |
| Native/Sino-Korean counter handling | ✅ |
| Layered pronunciation dictionary | ✅ |
| Optional g2pK expected pronunciation | ✅ |
| North-Korean lexical normalization | ✅ opt-in |
| Emotion intensity/control clamp | ✅ |
| Scene-to-scene escalation guard | ✅ |
| Character Emotion Reference Bank | ✅ |
| Deterministic N-candidate generation | ✅ |
| Faster-Whisper CER/WER QC | ✅ optional |
| Final-word / tail-cut check | ✅ |
| Clipping / silence / level QC | ✅ |
| Lightweight pitch sanity check | ✅ |
| Speaker similarity | ✅ optional SpeechBrain |
| Weighted candidate ranking | ✅ |
| Failure-specific retry | ✅ |
| `LOCKED` / `BEST_EFFORT` result | ✅ |
| JSON QC report | ✅ |
| CLI | ✅ |
| FastAPI health / text-prepare endpoint | ✅ |
| Windows setup script | ✅ |
| Agent `SKILL.md` | ✅ |

## Install

Python **3.12 is recommended** for a clean Qwen3-TTS environment.

### Windows

```powershell
git clone https://github.com/luvcool/Qwen3-TTS-12Hz-1.7B-Base-.git
cd Qwen3-TTS-12Hz-1.7B-Base-
.\scripts\install_windows.ps1
```

Or manually:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\activate
pip install -U pip
pip install -e ".[tts,korean,qc,api]"
```

Optional full speaker verification:

```powershell
pip install -e ".[speaker]"
```

## Quick check

```powershell
qwen3-korean-guard doctor
```

Text preparation can run without loading Qwen:

```powershell
qwen3-korean-guard prepare --text "H3 모델 3개와 PLC 2대를 테스트한다."
```

Typical output contains preserved original text, normalized text, TTS text, pronunciation replacements, and expected pronunciation.

## Voice-clone generation with Guard QC

```powershell
qwen3-korean-guard synthesize `
  --text "도혁아... 넌 처음부터 알고 있었어?" `
  --ref-audio "voices/miho/hurt_mid.wav" `
  --ref-text "내가 널 정말 믿었는데." `
  --emotion hurt `
  --secondary anger `
  --intensity 0.46 `
  --control 0.78 `
  --out-dir "outputs/scene_012_shot_004"
```

Result:

```text
outputs/scene_012_shot_004/
├─ candidates/
│  ├─ retry_0/
│  └─ retry_1/        # only if needed
├─ final.wav
└─ report.json
```

`report.json` records the exact text transforms, emotion plan, reference used, deterministic seed, all candidate QC results, failures, score, and final status.

## Character Emotion Reference Bank

For Base voice cloning, **reference selection is the emotion control surface**.

```json
{
  "character": "miho",
  "references": [
    {"path":"miho/neutral.wav", "text":"오늘은 조금 일찍 왔네.", "emotion":"neutral", "intensity":0.05, "control":0.90},
    {"path":"miho/anger_low.wav", "text":"지금 무슨 말을 하는 거야?", "emotion":"anger", "intensity":0.30, "control":0.90},
    {"path":"miho/anger_mid.wav", "text":"그만해. 더는 듣고 싶지 않아.", "emotion":"anger", "intensity":0.55, "control":0.78}
  ]
}
```

Pass the manifest with:

```powershell
--voice-manifest voices/miho/manifest.json
```

The guard selects the closest emotion/intensity/control reference. If a candidate is detected as overdriven, retry can move toward a lower-intensity reference.

## Emotion is state, not adjectives

Instead of letting an LLM endlessly escalate instructions such as “even angrier, almost screaming,” use a bounded schema:

```json
{
  "primary": "anger",
  "secondary": "hurt",
  "intensity": 0.46,
  "control": 0.82,
  "crying": 0.08,
  "shout": false
}
```

Automatic intensity is clamped, and a scene transition guard limits sudden escalation between adjacent dialogue lines.

## Korean pronunciation strategy

Drama Guard deliberately avoids a giant `str.replace()` list pretending to be Korean phonology.

Priority:

```text
user_override.json
  > project dictionary
  > technical dictionary
  > global dictionary
  > general normalization
  > optional g2pK pronunciation oracle
```

North-Korean-style lexical normalization such as `녀자 -> 여자`, `료리 -> 요리` is available but **off by default**. Foreign words such as `뉴스` and `뉴욕` are never rewritten as bogus “두음법칙” conversions.

## QC and TTS LOCK

A generated candidate may be checked for:

- ASR character/word error rate
- final-word presence
- clipping
- excessive silence
- implausible duration
- basic pitch/energy sanity
- optional speaker similarity
- emotion-reference target distance

Candidates are ranked with configurable weights. Passing candidates are preferred even if a failing candidate has a superficially higher raw score.

```text
LOCKED      = required checks passed
BEST_EFFORT = generated, but at least one required check still failed
```

Only `LOCKED` should automatically flow into a no-human-review drama pipeline. By default, ASR is required for `LOCKED`; disabling ASR produces a non-production `BEST_EFFORT` result unless policy is explicitly changed in config.

## Configuration

See `config/default.json`.

Important defaults:

```json
{
  "candidates": 3,
  "max_retries": 2,
  "automatic_max_intensity": 0.70,
  "require_asr_for_lock": true,
  "min_pronunciation": 0.88,
  "speaker_qc_enabled": false
}
```

Speaker QC is opt-in because it adds a heavy model dependency. ASR uses `faster-whisper`, avoiding coupling this environment to a second Transformers-pinned ASR stack.

## API

Install the API extra and run:

```powershell
.\scripts\run_api.ps1
```

Endpoints in v1.0:

- `GET /health`
- `POST /prepare`

The production synthesis path is intentionally CLI/Python-first in v1.0 so GPU model lifetime, reference-bank policy, and QC models can be configured explicitly rather than hidden behind unsafe defaults.

## Development / validation

```powershell
pip install -e ".[dev]"
pytest -q
```

The test suite covers Korean counters, unsafe two-sound-law cases, dictionary precedence, emotion clamping, scene escalation guard, audio metrics, tail detection, candidate ranking, and an end-to-end fake-backend retry-to-LOCK flow.

## Roadmap

- real Korean regression corpus with measured CER/WER baselines
- phoneme-level forced-alignment QC
- better emotional acoustic classifier
- per-character calibrated speaker thresholds
- persistent resident Qwen worker to avoid model reloads
- batch scene runner and drama-pipeline event hooks
- optional CustomVoice/VoiceDesign backend plugins

## Positioning

If all you need is **“call Qwen3-TTS and save a WAV,”** a lightweight Qwen wrapper is simpler.

If you need **“make 300 Korean drama lines, detect the broken takes, retry the right failures, preserve the character, and only release audio that passed policy,”** this is the layer built for that job.

---

**Qwen3-TTS Korean Drama Guard** — from *speech generation* to *speech reliability*.

> Qwen3-TTS is an upstream project by the Qwen team. This repository is an independent reliability harness and is not an official Qwen project.
