from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

from .config import GuardConfig
from .emotion import ReferenceBank
from .models import EmotionPlan
from .pipeline import KoreanDramaGuard


def _default_dictionary_paths(root: Path) -> list[Path]:
    return [root / "dictionary" / "global.json", root / "dictionary" / "technical.json", root / "dictionary" / "user_override.json"]


def _build_guard(ns, *, force_no_asr: bool = False) -> KoreanDramaGuard:
    cfg = GuardConfig.from_json(ns.config) if getattr(ns, "config", None) else GuardConfig()
    if force_no_asr or getattr(ns, "no_asr", False):
        cfg.asr_enabled = False
    if getattr(ns, "speaker_qc", False):
        cfg.speaker_qc_enabled = True
    root = Path(__file__).resolve().parents[2]
    dictionary_paths = _default_dictionary_paths(root)
    if getattr(ns, "dictionary", None):
        dictionary_paths.append(Path(ns.dictionary))
    bank = ReferenceBank.from_manifest(ns.voice_manifest) if getattr(ns, "voice_manifest", None) else ReferenceBank()
    return KoreanDramaGuard(cfg, dictionary_paths=dictionary_paths, reference_bank=bank)


def cmd_prepare(ns) -> int:
    guard = _build_guard(ns, force_no_asr=True)
    print(json.dumps(guard.prepare_text(ns.text).to_dict(), ensure_ascii=False, indent=2))
    return 0


def cmd_doctor(_ns) -> int:
    modules = ["qwen_tts", "torch", "soundfile", "numpy", "g2pk", "faster_whisper", "speechbrain", "fastapi", "uvicorn"]
    result = {m: bool(importlib.util.find_spec(m)) for m in modules}
    result["core_ready"] = all(result[m] for m in ["soundfile", "numpy"])
    result["tts_ready"] = all(result[m] for m in ["qwen_tts", "torch", "soundfile", "numpy"])
    result["full_qc_ready"] = result["tts_ready"] and result["faster_whisper"]
    print(json.dumps(result, indent=2))
    return 0


def cmd_synthesize(ns) -> int:
    guard = _build_guard(ns)
    plan = EmotionPlan(
        primary=ns.emotion,
        secondary=ns.secondary,
        intensity=ns.intensity,
        control=ns.control,
        crying=ns.crying,
        shout=ns.shout,
    )
    report = guard.synthesize(
        text=ns.text,
        ref_audio=ns.ref_audio,
        ref_text=ns.ref_text,
        output_dir=ns.out_dir,
        emotion=plan,
        emotion_override=ns.emotion_override,
    )
    selected = report["selected"]
    print(json.dumps({"status": report["status"], "output": selected["path"], "score": selected["score"], "qc": selected["qc"]}, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "LOCKED" else 2


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="qwen3-korean-guard", description="Korean reliability & drama guard for Qwen3-TTS")
    sub = p.add_subparsers(dest="command", required=True)

    doctor = sub.add_parser("doctor", help="Check local runtime dependencies")
    doctor.set_defaults(func=cmd_doctor)

    prep = sub.add_parser("prepare", help="Normalize Korean text and show expected pronunciation")
    prep.add_argument("--text", required=True)
    prep.add_argument("--config")
    prep.add_argument("--dictionary")
    prep.set_defaults(func=cmd_prepare)

    syn = sub.add_parser("synthesize", help="Generate candidates, QC them, retry, and lock the best")
    syn.add_argument("--text", required=True)
    syn.add_argument("--ref-audio", required=True)
    syn.add_argument("--ref-text", required=True)
    syn.add_argument("--out-dir", default="outputs/run")
    syn.add_argument("--config")
    syn.add_argument("--dictionary")
    syn.add_argument("--voice-manifest")
    syn.add_argument("--emotion", default="neutral")
    syn.add_argument("--secondary")
    syn.add_argument("--intensity", type=float, default=0.0)
    syn.add_argument("--control", type=float, default=0.8)
    syn.add_argument("--crying", type=float, default=0.0)
    syn.add_argument("--shout", action="store_true")
    syn.add_argument("--emotion-override", action="store_true")
    syn.add_argument("--no-asr", action="store_true")
    syn.add_argument("--speaker-qc", action="store_true")
    syn.set_defaults(func=cmd_synthesize)
    return p


def main() -> int:
    parser = build_parser()
    ns = parser.parse_args()
    return int(ns.func(ns))


if __name__ == "__main__":
    raise SystemExit(main())
