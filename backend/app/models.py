from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Literal


TaskStatus = Literal["queued", "extracting_audio", "transcribing", "summarizing", "completed", "failed"]


@dataclass
class TaskMetadata:
    id: str
    original_filename: str
    status: TaskStatus
    progress: int
    created_at: str
    updated_at: str
    error: str | None = None

    def to_dict(self) -> dict[str, object]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "TaskMetadata":
        return cls(
            id=str(data["id"]),
            original_filename=str(data["original_filename"]),
            status=data["status"],  # type: ignore[arg-type]
            progress=int(data["progress"]),
            created_at=str(data["created_at"]),
            updated_at=str(data["updated_at"]),
            error=None if data.get("error") is None else str(data.get("error")),
        )


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
