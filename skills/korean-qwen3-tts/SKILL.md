---
name: korean-qwen3-tts-guard
description: Reliable Korean Qwen3-TTS Base voice-cloning workflow with pronunciation preparation, emotion reference selection, multi-candidate QC, smart retry, and TTS LOCK.
---

# Korean Qwen3-TTS Guard

Use this skill whenever Korean dialogue is synthesized with Qwen3-TTS Base voice cloning.

## Mandatory rules

1. Never send raw Korean production dialogue directly to Qwen3-TTS.
2. Preserve `original_text`; use normalized `tts_text` separately.
3. Resolve project/user pronunciation dictionaries before generation.
4. Use g2pK primarily as expected-pronunciation/QC guidance, not as a blind text replacement engine.
5. Never treat Base voice cloning as if it supported CustomVoice `instruct` emotion control.
6. Represent emotion with a bounded schema (`primary`, `secondary`, `intensity`, `control`, `crying`).
7. Clamp automatic emotion intensity unless an explicit override is requested.
8. Prefer an emotion/intensity-matched reference from the character reference bank.
9. Generate multiple candidates for production dialogue.
10. Run ASR pronunciation/tail QC before `TTS LOCK` when ASR is available.
11. Reject clipping, obvious tail truncation, and severe speaker drift.
12. Retry with a deterministic new seed and failure-specific policy.
13. Only `LOCKED` audio should automatically continue to downstream duration/video generation.
14. `BEST_EFFORT` requires review or a policy decision from the caller.

## Agent flow

```text
Dialogue Final
 -> prepare
 -> bounded EmotionPlan
 -> reference selection
 -> Qwen3-TTS Base candidates
 -> ASR/audio/speaker QC
 -> rank
 -> smart retry if needed
 -> LOCKED final.wav + report.json
```

## Commands

```powershell
qwen3-korean-guard doctor
qwen3-korean-guard prepare --text "H3 모델 3개를 테스트한다."
qwen3-korean-guard synthesize --text "내가 널 믿었는데..." --ref-audio voices/miho/sad_mid.wav --ref-text "내가 정말 바보였네." --emotion sadness --intensity 0.50 --control 0.78 --out-dir outputs/scene_12
```

## Interpretation of result

- `LOCKED`: required QC passed; safe for automated downstream use.
- `BEST_EFFORT`: generation finished but required QC did not fully pass.
- Always inspect `report.json` for candidate scores, failures, seeds, and normalized text when debugging.
