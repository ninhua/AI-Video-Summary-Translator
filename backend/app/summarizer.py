from __future__ import annotations

from typing import Protocol


class ChatClient(Protocol):
    async def complete(self, messages: list[dict[str, str]], *, temperature: float = 0.2) -> str:
        ...


def chunk_transcript_segments(
    segments: list[dict[str, object]],
    *,
    max_chars: int = 6000,
) -> list[list[dict[str, object]]]:
    chunks: list[list[dict[str, object]]] = []
    current: list[dict[str, object]] = []
    current_chars = 0

    for segment in segments:
        text = str(segment.get("text", ""))
        text_len = len(text)
        if current and current_chars + text_len > max_chars:
            chunks.append(current)
            current = []
            current_chars = 0
        current.append(segment)
        current_chars += text_len

    if current:
        chunks.append(current)
    return chunks


def format_segments(segments: list[dict[str, object]]) -> str:
    lines: list[str] = []
    for segment in segments:
        start = float(segment.get("start", 0.0))
        end = float(segment.get("end", start))
        text = str(segment.get("text", "")).strip()
        lines.append(f"[{_format_time(start)} - {_format_time(end)}] {text}")
    return "\n".join(lines)


async def summarize_transcript(
    transcript: dict[str, object],
    *,
    client: ChatClient,
    max_chars: int = 6000,
) -> str:
    segments = list(transcript.get("segments", []))
    chunks = chunk_transcript_segments(segments, max_chars=max_chars)

    partial_summaries: list[str] = []
    for index, chunk in enumerate(chunks, start=1):
        content = format_segments(chunk)
        partial_summaries.append(
            await client.complete(
                [
                    {
                        "role": "system",
                        "content": "你是擅长整理视频内容的中文笔记助手。请保留关键事实和时间线。",
                    },
                    {
                        "role": "user",
                        "content": f"这是视频转写的第 {index}/{len(chunks)} 段，请输出本段要点、时间线和重要细节：\n\n{content}",
                    },
                ],
                temperature=0.2,
            )
        )

    joined = "\n\n".join(f"## 分段摘要 {index}\n{summary}" for index, summary in enumerate(partial_summaries, start=1))
    return await client.complete(
        [
            {
                "role": "system",
                "content": "你是中文视频总结助手。输出 Markdown，不要编造转写中没有的信息。",
            },
            {
                "role": "user",
                "content": (
                    "请把下面的分段摘要合并成结构化中文总结，必须包含这些标题："
                    "视频概览、核心要点、章节/时间线、重要细节、结论、可执行待办。\n\n"
                    f"{joined}"
                ),
            },
        ],
        temperature=0.2,
    )


def _format_time(seconds: float) -> str:
    total_seconds = int(seconds)
    minutes, second = divmod(total_seconds, 60)
    hour, minute = divmod(minutes, 60)
    if hour:
        return f"{hour:02d}:{minute:02d}:{second:02d}"
    return f"{minute:02d}:{second:02d}"
