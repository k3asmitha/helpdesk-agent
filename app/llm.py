import os
from functools import lru_cache
from .config import GEMINI_MODEL, GROQ_MODEL

@lru_cache
def _models():
    models = []
    if os.getenv("GOOGLE_API_KEY"):
        from langchain_google_genai import ChatGoogleGenerativeAI
        models.append(ChatGoogleGenerativeAI(model=GEMINI_MODEL, max_retries=1))
    if os.getenv("GROQ_API_KEY"):
        from langchain_groq import ChatGroq
        models.append(ChatGroq(model=GROQ_MODEL, temperature=0, max_retries=1))
    if not models:
        raise RuntimeError("Set GOOGLE_API_KEY or GROQ_API_KEY in .env")
    return models

def invoke(messages, tools=None):
    """Try Gemini first, then Groq."""
    models = [m.bind_tools(tools) if tools else m for m in _models()]
    return models[0].with_fallbacks(models[1:]).invoke(messages)
