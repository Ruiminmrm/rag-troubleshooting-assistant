"""RAG troubleshooting assistant.

Loads settings from the project's .env file (if present) as soon as any
`rag` module is imported. Variables already set in the environment win.
"""
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=False)
