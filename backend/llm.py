from backend.config import OPENAI_API_KEY, OPENAI_MODEL

def optional_llm_summary(description: str) -> str | None:
    """Use an OpenAI-compatible chat completion when configured; fail safely to local logic."""
    if not OPENAI_API_KEY:
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "Summarize this IT incident in one concise sentence. Do not invent facts."},
                {"role": "user", "content": description},
            ],
            temperature=0.2,
            max_tokens=100,
        )
        return (response.choices[0].message.content or "").strip() or None
    except Exception:
        # The core workflow remains usable if the optional model/API is unavailable.
        return None
