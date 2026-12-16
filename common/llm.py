import os

from langchain_ollama import ChatOllama


def get_llm(temperature: float = 0.2) -> ChatOllama:
    return ChatOllama(
        model=os.getenv("OLLAMA_MODEL", "qwen2.5:7b"),
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        temperature=temperature,
        num_ctx=8192,  # Ollama's default context can silently cut off page text
    )
