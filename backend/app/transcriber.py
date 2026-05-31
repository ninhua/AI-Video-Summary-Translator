from __future__ import annotations

from pathlib import Path

from .config import Settings


def transcribe_audio(audio_path: Path, settings: Settings) -> dict[str, object]:
    from faster_whisper import WhisperModel

    model = WhisperModel(
        settings.whisper_model,
        device=settings.whisper_device,
        compute_type=settings.whisper_compute_type,
    )
    segments, info = model.transcribe(str(audio_path), vad_filter=True)
    transcript_segments = [
        {
            "start": float(segment.start),
            "end": float(segment.end),
            "text": segment.text.strip(),
        }
        for segment in segments
    ]
    return {
        "language": info.language,
        "duration": info.duration,
        "segments": transcript_segments,
        "text": "\n".join(segment["text"] for segment in transcript_segments),
    }
