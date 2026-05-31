from __future__ import annotations

import json
import shutil
import uuid
from pathlib import Path

from .models import TaskMetadata, TaskStatus, utc_now_iso


class TaskStorage:
    def __init__(self, root: Path):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def task_dir(self, task_id: str) -> Path:
        return self.root / task_id

    def metadata_path(self, task_id: str) -> Path:
        return self.task_dir(task_id) / "metadata.json"

    def create_task(self, original_filename: str) -> TaskMetadata:
        task_id = uuid.uuid4().hex
        now = utc_now_iso()
        task = TaskMetadata(
            id=task_id,
            original_filename=original_filename,
            status="queued",
            progress=0,
            created_at=now,
            updated_at=now,
            error=None,
        )
        self.task_dir(task_id).mkdir(parents=True, exist_ok=False)
        self._write_metadata(task)
        return task

    def save_upload(self, task_id: str, source_file, filename: str) -> Path:
        suffix = Path(filename).suffix or ".video"
        destination = self.task_dir(task_id) / f"source{suffix}"
        with destination.open("wb") as handle:
            shutil.copyfileobj(source_file, handle)
        return destination

    def get_task(self, task_id: str) -> TaskMetadata:
        path = self.metadata_path(task_id)
        if not path.exists():
            raise FileNotFoundError(task_id)
        return TaskMetadata.from_dict(json.loads(path.read_text(encoding="utf-8")))

    def list_tasks(self) -> list[TaskMetadata]:
        tasks: list[TaskMetadata] = []
        for metadata_path in self.root.glob("*/metadata.json"):
            try:
                tasks.append(TaskMetadata.from_dict(json.loads(metadata_path.read_text(encoding="utf-8"))))
            except (KeyError, json.JSONDecodeError, OSError):
                continue
        return sorted(tasks, key=lambda item: item.created_at, reverse=True)

    def update_task(
        self,
        task_id: str,
        *,
        status: TaskStatus | None = None,
        progress: int | None = None,
        error: str | None = None,
    ) -> TaskMetadata:
        task = self.get_task(task_id)
        if status is not None:
            task.status = status
        if progress is not None:
            task.progress = max(0, min(100, progress))
        task.error = error
        task.updated_at = utc_now_iso()
        self._write_metadata(task)
        return task

    def save_transcript(self, task_id: str, transcript: dict[str, object]) -> Path:
        path = self.task_dir(task_id) / "transcript.json"
        path.write_text(json.dumps(transcript, ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    def read_transcript(self, task_id: str) -> dict[str, object]:
        path = self.task_dir(task_id) / "transcript.json"
        if not path.exists():
            raise FileNotFoundError(path)
        return json.loads(path.read_text(encoding="utf-8"))

    def save_summary(self, task_id: str, summary: str) -> Path:
        path = self.task_dir(task_id) / "summary.md"
        path.write_text(summary, encoding="utf-8")
        return path

    def read_summary(self, task_id: str) -> str:
        path = self.task_dir(task_id) / "summary.md"
        if not path.exists():
            raise FileNotFoundError(path)
        return path.read_text(encoding="utf-8")

    def _write_metadata(self, task: TaskMetadata) -> None:
        self.metadata_path(task.id).write_text(
            json.dumps(task.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
