"""Rewrite raw spoken transcript into professional book prose."""

import os
import re

import requests


def polish_chapter_prose(raw_text: str, model: str | None = None) -> tuple[str, list[str]]:
    """Polish spoken transcript into a clean topic title and professional paragraphs."""
    cleaned = re.sub(r"\b(um|uh|you know|like,|so yeah|basically)\b", "", raw_text, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    ollama_model = model or os.getenv("OLLAMA_MODEL", "mistral")
    try:
        resp = requests.post(
            f"{ollama_url}/api/generate",
            json={
                "model": ollama_model,
                "prompt": (
                    "Rewrite this spoken course transcript into a concise, professional book "
                    "section. Return the first line as a short Chapter Title, followed by "
                    "2-3 clean paragraphs:\n\n" + cleaned[:3500]
                ),
                "stream": False,
            },
            timeout=20,
        )
        if resp.status_code == 200:
            text = resp.json().get("response", "").strip()
            lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
            if len(lines) >= 2:
                title = lines[0].lstrip("#").strip()
                return title, lines[1:]
    except requests.RequestException:
        return _fallback_polish(cleaned)
    return _fallback_polish(cleaned)


def _fallback_polish(cleaned: str) -> tuple[str, list[str]]:

    sentences = [s.strip().capitalize() for s in re.split(r"(?<=[.!?])\s+", cleaned) if s.strip()]
    if not sentences:
        sentences = [cleaned]
    paragraphs = [" ".join(sentences[i : i + 4]) for i in range(0, len(sentences), 4)]
    first = sentences[0].rstrip(".!?")
    title = (first[:60] + "...") if len(first) > 60 else first
    return title, paragraphs
