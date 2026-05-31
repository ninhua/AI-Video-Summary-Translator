from __future__ import annotations


def build_chat_completion_payload(
    *,
    model: str,
    messages: list[dict[str, str]],
    temperature: float = 0.2,
) -> dict[str, object]:
    return {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "stream": False,
    }


class DeepSeekClient:
    def __init__(self, *, api_key: str, model: str, base_url: str = "https://api.deepseek.com"):
        if not api_key:
            raise ValueError("DEEPSEEK_API_KEY is required")
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")

    async def complete(self, messages: list[dict[str, str]], *, temperature: float = 0.2) -> str:
        import httpx

        payload = build_chat_completion_payload(
            model=self.model,
            messages=messages,
            temperature=temperature,
        )
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json=payload,
            )
            response.raise_for_status()
        data = response.json()
        return str(data["choices"][0]["message"]["content"]).strip()
