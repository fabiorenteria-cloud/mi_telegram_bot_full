
# services/ai_service.py
import os
import openai
openai.api_key = os.getenv("OPENAI_API_KEY")
MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

def summarize_text(text: str, max_tokens=200) -> str:
    if not text:
        return ""
    if len(text) > 30000:
        text = text[:30000]
    prompt = (
        "Resume en 3-5 líneas el siguiente contenido, resaltando lo más relevante "
        "y separando en frases cortas:\n\n" + text
    )
    try:
        resp = openai.ChatCompletion.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=0.2,
        )
        summary = resp["choices"][0]["message"]["content"].strip()
        return summary
    except Exception:
        return text[:300] + ("..." if len(text) > 300 else "")
