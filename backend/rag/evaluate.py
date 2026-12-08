"""Measure retrieval quality: how often the right file is in the top-k results.

Run from backend/:  python -m rag.evaluate          (default k=3)
                    python -m rag.evaluate --k 5
"""
import argparse
import json
from pathlib import Path

from rag.retrieve import retrieve

QUESTIONS = Path(__file__).resolve().parents[1] / "eval" / "questions.jsonl"


def load_questions() -> list[dict]:
    lines = QUESTIONS.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def main(k: int = 3) -> float:
    qs = load_questions()
    hits = 0
    for q in qs:
        sources = [h["source"] for h in retrieve(q["question"], k=k)]
        ok = q["expected_source"] in sources
        hits += ok
        print(f"{'OK  ' if ok else 'MISS'}  {q['question'][:60]:<60}  -> {sources}")
    rate = hits / len(qs)
    print(f"\nhit rate@{k}: {hits}/{len(qs)} = {rate:.0%}")
    return rate


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--k", type=int, default=3)
    main(parser.parse_args().k)
