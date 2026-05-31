import json
import os
import tempfile
import unittest
from pathlib import Path


class ConfigTests(unittest.TestCase):
    def test_loads_deepseek_settings_from_env_file(self):
        from backend.app.config import load_settings

        with tempfile.TemporaryDirectory() as tmp:
            env_path = Path(tmp) / ".env"
            env_path.write_text(
                "DEEPSEEK_API_KEY=test-key\nDEEPSEEK_MODEL=deepseek-test\n",
                encoding="utf-8",
            )

            settings = load_settings(env_path)

        self.assertEqual(settings.deepseek_api_key, "test-key")
        self.assertEqual(settings.deepseek_model, "deepseek-test")


class DeepSeekClientTests(unittest.TestCase):
    def test_builds_openai_compatible_summary_request(self):
        from backend.app.deepseek import build_chat_completion_payload

        payload = build_chat_completion_payload(
            model="deepseek-test",
            messages=[{"role": "user", "content": "总结这段内容"}],
            temperature=0.2,
        )

        self.assertEqual(payload["model"], "deepseek-test")
        self.assertEqual(payload["temperature"], 0.2)
        self.assertEqual(payload["messages"][0]["role"], "user")
        self.assertIn("content", payload["messages"][0])


class SummaryChunkingTests(unittest.TestCase):
    def test_chunks_long_transcript_without_dropping_segments(self):
        from backend.app.summarizer import chunk_transcript_segments

        segments = [
            {"start": index * 10.0, "end": index * 10.0 + 8.0, "text": f"第{index}段内容"}
            for index in range(12)
        ]

        chunks = chunk_transcript_segments(segments, max_chars=35)
        flattened = [segment for chunk in chunks for segment in chunk]

        self.assertGreater(len(chunks), 1)
        self.assertEqual(flattened, segments)
        self.assertTrue(all(sum(len(item["text"]) for item in chunk) <= 35 for chunk in chunks))


class TaskStorageTests(unittest.TestCase):
    def test_creates_and_updates_task_metadata(self):
        from backend.app.storage import TaskStorage

        with tempfile.TemporaryDirectory() as tmp:
            storage = TaskStorage(Path(tmp))
            task = storage.create_task("lesson.mp4")
            storage.update_task(task.id, status="transcribing", progress=45, error=None)
            loaded = storage.get_task(task.id)

        self.assertEqual(loaded.original_filename, "lesson.mp4")
        self.assertEqual(loaded.status, "transcribing")
        self.assertEqual(loaded.progress, 45)
        self.assertIsNone(loaded.error)

    def test_persists_transcript_and_summary_files(self):
        from backend.app.storage import TaskStorage

        with tempfile.TemporaryDirectory() as tmp:
            storage = TaskStorage(Path(tmp))
            task = storage.create_task("lesson.mp4")
            transcript = {"segments": [{"start": 0.0, "end": 1.0, "text": "你好"}], "text": "你好"}
            storage.save_transcript(task.id, transcript)
            storage.save_summary(task.id, "# 视频概览\n\n你好")

            saved_transcript = json.loads((Path(tmp) / task.id / "transcript.json").read_text(encoding="utf-8"))
            saved_summary = (Path(tmp) / task.id / "summary.md").read_text(encoding="utf-8")

        self.assertEqual(saved_transcript, transcript)
        self.assertIn("视频概览", saved_summary)


if __name__ == "__main__":
    unittest.main()
