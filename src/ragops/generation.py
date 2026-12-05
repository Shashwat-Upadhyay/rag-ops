"""Answer generation. Uses Gemini if GEMINI_API_KEY is set, otherwise a simple extractive answer."""
import os
import re

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

NO_ANSWER = "I could not find this in the company documents."


def build_prompt(template: str, question: str, chunks: list[dict]) -> str:
    ctx = "\n\n".join(f"[{c['source']}] {c['text']}" for c in chunks)
    return template.format(context=ctx, question=question)


def _extractive_answer(question: str, chunks: list[dict]) -> str:
    """Select the most relevant sentences from top chunks for a clean fallback answer."""
    q_tokens = _tokens(question)
    candidates: list[tuple[float, int, str]] = []
    for rank, chunk in enumerate(chunks[:3]):
        text = re.sub(r"\s+", " ", chunk["text"]).strip()
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 20]
        if not sentences:
            sentences = [text]
        for sent in sentences:
            s_tokens = _tokens(sent)
            overlap = len(q_tokens & s_tokens) / max(len(q_tokens), 1)
            score = overlap + (0.15 / (rank + 1))
            candidates.append((score, rank, sent))
    candidates.sort(key=lambda x: (-x[0], x[1]))
    picked: list[str] = []
    for _, _, sent in candidates:
        if sent not in picked:
            picked.append(sent)
        if len(picked) == 3:
            break
    summary = " ".join(picked) if picked else chunks[0]["text"]
    return f"According to {chunks[0]['source']}: {summary}"


def generate_answer(question: str, chunks: list[dict], template: str, cfg: dict) -> tuple[str, str]:
    """Returns (answer, mode) where mode is 'gemini' or 'extractive'."""
    key = os.getenv("GEMINI_API_KEY")
    if key:
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=key)
            resp = client.models.generate_content(
                model=cfg["llm"]["model"],
                contents=build_prompt(template, question, chunks),
                config=types.GenerateContentConfig(temperature=cfg["llm"].get("temperature", 0.0)),
            )
            return (resp.text or NO_ANSWER).strip(), "gemini"
        except Exception as e:  # network/quota errors: fall back, don't crash
            print(f"[generation] Gemini failed, using extractive answer: {e}")
    return _extractive_answer(question, chunks), "extractive"


def _tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in ENGLISH_STOP_WORDS and len(t) > 2}


def groundedness(answer: str, chunks: list[dict]) -> float:
    """Share of the answer's content words that appear in the retrieved context (0..1).
    A cheap lexical proxy: low values suggest the answer may contain unsupported content."""
    a = _tokens(answer)
    if not a:
        return 0.0
    ctx = _tokens(" ".join(c["text"] for c in chunks))
    return round(len(a & ctx) / len(a), 3)
