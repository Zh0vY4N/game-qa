import re
from pathlib import Path

from bs4 import BeautifulSoup

from src.config import get_data_dir


def load_file(file_path: str | Path) -> str:
    """加载本地文件（HTML/MD/TXT），返回纯文本"""
    file_path = Path(file_path)
    suffix = file_path.suffix.lower()
    content = file_path.read_text(encoding="utf-8")

    if suffix in (".html", ".htm"):
        soup = BeautifulSoup(content, "lxml")
        for tag in soup.find_all(["script", "style"]):
            tag.decompose()
        return soup.get_text(separator="\n", strip=True)
    else:
        return content


def load_and_save(file_path: str | Path, game_name: str) -> str:
    """加载文件并保存到游戏数据目录"""
    text = load_file(file_path)
    data_dir = get_data_dir() / game_name
    data_dir.mkdir(parents=True, exist_ok=True)

    src = Path(file_path)
    safe_name = re.sub(r'[<>:"/\\|?*]', "_", src.stem)[:80]
    dest = data_dir / f"{safe_name}{src.suffix}"
    dest.write_text(text, encoding="utf-8")

    return text


def load_directory(dir_path: str | Path, game_name: str) -> list[str]:
    """批量加载目录下的所有文本文件"""
    dir_path = Path(dir_path)
    texts = []
    for f in sorted(dir_path.rglob("*")):
        if f.suffix.lower() in (".txt", ".md", ".html", ".htm"):
            texts.append(load_and_save(f, game_name))
    return texts
