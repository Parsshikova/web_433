import httpx

MODEL_NAME = "qwen-1.7b"
LM_STUDIO_URL = "http://localhost:1234/v1/chat/completions"

SYSTEM_PROMPT = "Ты эксперт в различных областях и помогаешь пользователю"


async def llm(messages: list[dict]) -> str:
    """
    Принимает историю сообщений в формате
    [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}],
    добавляет системный промпт и отправляет запрос в LM Studio.
    Возвращает текст ответа модели.
    """
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            *messages,
        ],
        "temperature": 0.7,
        "max_tokens": 4086,
        "stream": False,
    }

    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(LM_STUDIO_URL, json=payload)
        resp.raise_for_status()

    data = resp.json()

    # в OpenAI-совместимом API ответ лежит здесь
    return data["choices"][0]["message"]["content"]
