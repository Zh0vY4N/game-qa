import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from src.config import get_data_dir


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def fetch_page(url: str) -> BeautifulSoup | None:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        return BeautifulSoup(resp.text, "lxml")
    except Exception as e:
        print(f"[爬虫] 获取页面失败: {url} - {e}")
        return None


def extract_text(soup: BeautifulSoup) -> str:
    # 移除脚本、样式、导航等无关元素
    for tag in soup.find_all(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    # 尝试找主内容区域
    content = (
        soup.find("div", {"id": "mw-content-text"})
        or soup.find("div", {"class": "mw-parser-output"})
        or soup.find("article")
        or soup.find("main")
        or soup.find("body")
    )

    if not content:
        return ""

    # 保留标题结构
    lines = []
    for elem in content.find_all(["h1", "h2", "h3", "h4", "p", "li", "table"]):
        text = elem.get_text(strip=True)
        if not text:
            continue
        if elem.name.startswith("h"):
            level = int(elem.name[1])
            lines.append(f"\n{'#' * level} {text}\n")
        elif elem.name == "li":
            lines.append(f"- {text}")
        else:
            lines.append(text)

    return "\n".join(lines)


def extract_links(soup: BeautifulSoup, base_url: str, same_domain: bool = True) -> list[str]:
    links = []
    base_domain = urlparse(base_url).netloc
    for a in soup.find_all("a", href=True):
        href = urljoin(base_url, a["href"])
        parsed = urlparse(href)
        if parsed.scheme not in ("http", "https"):
            continue
        if same_domain and parsed.netloc != base_domain:
            continue
        # 排除特殊页面
        path = parsed.path
        if any(skip in path for skip in [":", "Special:", "Talk:", "User:", "File:", "Template:", "Help:", "Category:"]):
            continue
        links.append(href.split("#")[0])  # 去掉锚点
    return list(dict.fromkeys(links))  # 去重保序


def crawl_wiki(start_url: str, game_name: str, max_pages: int = 50) -> list[dict]:
    """爬取 Wiki 网站，返回 [{url, title, text}, ...]"""
    visited = set()
    to_visit = [start_url]
    results = []
    data_dir = get_data_dir() / game_name
    data_dir.mkdir(parents=True, exist_ok=True)

    while to_visit and len(results) < max_pages:
        url = to_visit.pop(0)
        if url in visited:
            continue
        visited.add(url)

        soup = fetch_page(url)
        if not soup:
            continue

        title = soup.title.string if soup.title else url
        text = extract_text(soup)
        if len(text) < 100:  # 跳过内容太少的页面
            continue

        results.append({"url": url, "title": title, "text": text})

        # 获取同域链接继续爬
        links = extract_links(soup, url)
        for link in links:
            if link not in visited:
                to_visit.append(link)

        time.sleep(0.5)  # 礼貌延迟

    # 保存到本地
    for i, page in enumerate(results):
        safe_name = re.sub(r'[<>:"/\\|?*]', "_", page["title"])[:80]
        filepath = data_dir / f"{safe_name}.md"
        filepath.write_text(
            f"# {page['title']}\n\n来源: {page['url']}\n\n{page['text']}",
            encoding="utf-8",
        )

    return results
