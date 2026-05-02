from langchain_core.language_models import BaseChatModel
from src.config import load_config


def get_llm() -> BaseChatModel:
    config = load_config()
    provider = config["llm"]["provider"]

    if provider == "ollama":
        from langchain_ollama import ChatOllama
        cfg = config["llm"]["ollama"]
        return ChatOllama(
            model=cfg["model"],
            base_url=cfg.get("base_url", "http://localhost:11434"),
        )

    elif provider == "openai":
        from langchain_openai import ChatOpenAI
        cfg = config["llm"]["openai"]
        return ChatOpenAI(
            api_key=cfg["api_key"],
            model=cfg["model"],
        )

    elif provider == "deepseek":
        from langchain_openai import ChatOpenAI
        cfg = config["llm"]["deepseek"]
        return ChatOpenAI(
            api_key=cfg["api_key"],
            model=cfg["model"],
            base_url=cfg.get("base_url", "https://api.deepseek.com/v1"),
        )

    else:
        raise ValueError(f"不支持的 LLM 提供者: {provider}")
