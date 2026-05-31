from __future__ import annotations

from pathlib import Path

from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from .config import load_settings
from .pipeline import run_task
from .storage import TaskStorage

settings = load_settings()
storage = TaskStorage(settings.data_dir)

app = FastAPI(title="Local Video Summary Tool")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/tasks")
def create_task(background_tasks: BackgroundTasks, file: UploadFile = File(...)) -> dict[str, object]:
    task = storage.create_task(file.filename or "video")
    with file.file as source:
        video_path = storage.save_upload(task.id, source, file.filename or "video")
    background_tasks.add_task(run_task, task.id, Path(video_path), storage=storage, settings=settings)
    return task.to_dict()


@app.get("/api/tasks")
def list_tasks() -> list[dict[str, object]]:
    return [task.to_dict() for task in storage.list_tasks()]


@app.get("/api/tasks/{task_id}")
def get_task(task_id: str) -> dict[str, object]:
    try:
        return storage.get_task(task_id).to_dict()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Task not found") from exc


@app.get("/api/tasks/{task_id}/transcript")
def get_transcript(task_id: str) -> dict[str, object]:
    try:
        return storage.read_transcript(task_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Transcript not found") from exc


@app.get("/api/tasks/{task_id}/summary")
def get_summary(task_id: str) -> dict[str, str]:
    try:
        return {"summary": storage.read_summary(task_id)}
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Summary not found") from exc
