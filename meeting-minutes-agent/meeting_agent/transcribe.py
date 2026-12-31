# -*- coding: utf-8 -*-
"""语音转写：faster-whisper（本地、离线、CPU 可跑）。"""
from __future__ import annotations

from pathlib import Path

from . import config

_model = None


def _get_model():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel

        _model = WhisperModel(
            config.WHISPER_MODEL,
            device=config.WHISPER_DEVICE,
            compute_type=config.WHISPER_COMPUTE,
        )
    return _model


def transcribe(audio_path: str | Path, language: str = "zh") -> dict:
    """把音频转成文字，返回 text + 带时间戳的 segments。"""
    model = _get_model()
    segments, info = model.transcribe(
        str(audio_path), language=language, vad_filter=True
    )
    segs = []
    for seg in segments:
        segs.append(
            {
                "start": round(seg.start, 1),
                "end": round(seg.end, 1),
                "text": seg.text.strip(),
            }
        )
    return {
        "text": "\n".join(s["text"] for s in segs),
        "segments": segs,
        "duration": round(info.duration, 1),
    }
