# v1.0 Validation Record

Date: 2026-08-28

## Passed locally

- Python source compile check: PASS
- `unittest` regression/integration suite: PASS
- `pytest` suite with third-party plugin autoload disabled: PASS
- Editable install using existing local build tooling: PASS
- Wheel build (`pip wheel --no-deps --no-build-isolation`): PASS
- CLI `prepare` smoke test: PASS
- Korean counter + attached-particle regression (`3개가 -> 세 개가`): PASS
- Unsafe foreign-word regression (`뉴스`, `뉴욕` unchanged): PASS
- Layered dictionary longest-match behavior: PASS
- Emotion clamp + scene transition guard: PASS
- Audio clipping/silence/pitch-sanity metrics: PASS
- Tail-cut lexical detector: PASS
- Multi-candidate fake-backend retry -> `LOCKED`: PASS
- Qwen Base adapter call shape (`from_pretrained` -> `generate_voice_clone`) using a mocked qwen module: PASS
- FastAPI route construction (`/health`, `/prepare`): PASS

## Environment limitations

The validation container did not have `qwen_tts`, `faster_whisper`, or `g2pk` installed and did not contain Qwen3-TTS 1.7B model weights. Therefore this record does **not** claim a real-GPU acoustic benchmark of Qwen3-TTS 1.7B or Whisper CER on a Korean corpus.

The code deliberately reports missing optional runtime capabilities through `qwen3-korean-guard doctor`. Production acceptance should additionally run a local Korean regression corpus with the real model, the intended reference voices, and the intended ASR model.

## Production gate recommendation

Before declaring a specific machine/voice bank production-calibrated:

1. Run at least 100 representative Korean lines covering counters, English/acronyms, proper names, emotional dialogue, and sentence-final particles.
2. Record real CER/WER and tail-cut rate.
3. Calibrate speaker-similarity threshold per character if speaker QC is enabled.
4. Calibrate emotion-reference intensity labels per actor/character.
5. Keep the generated validation report with the deployed model/checkpoint and dictionary revision.
