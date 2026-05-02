from langchain_text_splitters import RecursiveCharacterTextSplitter
from src.config import load_config


def split_text(text: str, metadata: dict | None = None) -> list:
    """将文本按段落切分为文档块"""
    config = load_config()
    chunk_size = config["retrieval"]["chunk_size"]
    chunk_overlap = config["retrieval"]["chunk_overlap"]

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n## ", "\n### ", "\n\n", "\n", "。", ".", " "],
    )

    from langchain_core.documents import Document
    doc = Document(page_content=text, metadata=metadata or {})
    return splitter.split_documents([doc])
