from __future__ import annotations

import asyncio
from pathlib import Path

from .config import Settings
from .deepseek import DeepSeekClient
from .media import extract_audio
from .storage import TaskStorage
from .summarizer import summarize_transcript
from .transcriber import transcribe_audio


def run_task(task_id: str, video_path: Path, *, storage: TaskStorage, settings: Settings) -> None:
    try:
        storage.update_task(task_id, status="extracting_audio", progress=10, error=None)
        audio_path = storage.task_dir(task_id) / "audio.wav"
        extract_audio(video_path, audio_path)

        storage.update_task(task_id, status="transcribing", progress=35, error=None)
        transcript = transcribe_audio(audio_path, settings)
        storage.save_transcript(task_id, transcript)

        storage.update_task(task_id, status="summarizing", progress=75, error=None)
        client = DeepSeekClient(
            api_key=settings.deepseek_api_key,
            model=settings.deepseek_model,
            base_url=settings.deepseek_base_url,
        )
        summary = asyncio.run(summarize_transcript(transcript, client=client))
        storage.save_summary(task_id, summary)
        storage.update_task(task_id, status="completed", progress=100, error=None)
    except Exception as exc:
        storage.update_task(task_id, status="failed", progress=100, error=str(exc))
