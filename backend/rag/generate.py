"""Ask an LLM to answer from the retrieved chunks only, with citations.

Works with the OpenAI API or a local Ollama model (OpenAI-compatible API):
  OpenAI:  OPENAI_API_KEY=sk-...   LLM_MODEL=<a small chat model>
  Ollama:  LLM_BASE_URL=http://localhost:11434/v1   LLM_MODEL=llama3.1:8b
"""
import os
from functools import lru_cache

from openai import OpenAI

MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

SYSTEM = (
    "You are a troubleshooting assistant for test and R&D engineers. "
    "Answer only from the numbered context. Cite the sources you use as [1], [2]. "
    "Give a likely cause and concrete next steps. "
    "If the context does not contain the answer, say that you do not know."
)


@lru_cache(maxsize=1)
def _client() -> OpenAI:
    return OpenAI(
        base_url=os.getenv("LLM_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY") or "ollama",
    )


def build_context(hits: list[dict]) -> str:
    return "\n\n".join(
        f"[{i + 1}] ({h['source']})\n{h['content']}" for i, h in enumerate(hits)
    )


def answer(question: str, hits: list[dict]) -> str:
    if not hits:
        return "I found nothing relevant in the documents or logs."
    resp = _client().chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Context:\n{build_context(hits)}\n\nQuestion: {question}"},
        ],
    )
    return resp.choices[0].message.content
