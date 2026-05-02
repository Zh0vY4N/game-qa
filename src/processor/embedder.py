import os
from pathlib import Path

from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

from src.config import load_config, get_db_dir

# 默认使用 HuggingFace 镜像，解决国内下载问题
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")


def get_embeddings():
    config = load_config()
    embedding_type = config["embedding"].get("type", "huggingface")

    if embedding_type == "ollama":
        from langchain_ollama import OllamaEmbeddings
        return OllamaEmbeddings(
            model=config["embedding"]["model"],
            base_url=config["llm"]["ollama"].get("base_url", "http://localhost:11434"),
        )
    else:
        from langchain_community.embeddings import HuggingFaceEmbeddings
        return HuggingFaceEmbeddings(model_name=config["embedding"]["model"])


def get_vectorstore(game_name: str) -> Chroma:
    embeddings = get_embeddings()
    db_path = get_db_dir() / game_name
    db_path.mkdir(parents=True, exist_ok=True)
    return Chroma(
        collection_name=game_name,
        embedding_function=embeddings,
        persist_directory=str(db_path),
    )


def add_documents(game_name: str, docs: list[Document]):
    """将文档块添加到向量数据库"""
    vs = get_vectorstore(game_name)
    vs.add_documents(docs)


def search(game_name: str, query: str, k: int | None = None) -> list[Document]:
    """检索相似文档"""
    config = load_config()
    if k is None:
        k = config["retrieval"]["top_k"]
    vs = get_vectorstore(game_name)
    return vs.similarity_search(query, k=k)


def list_collections() -> list[str]:
    """列出所有已导入的游戏"""
    db_dir = get_db_dir()
    return [d.name for d in db_dir.iterdir() if d.is_dir()]
