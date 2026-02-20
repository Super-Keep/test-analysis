from typing import Optional

import json
import httpx
from bs4 import BeautifulSoup
from services.search import search_competitor


async def collect_competitor_data(name: str, website: Optional[str] = None) -> dict:
    """采集竞品信息，返回分类数据"""
    data = {"features": [], "pricing": [], "company_info": []}
    sources = []

    # 1. 搜索相关页面
    queries = [
        f"{name} product features",
        f"{name} pricing plans",
        f"{name} company about",
    ]
    categories = ["features", "pricing", "company_info"]

    for query, category in zip(queries, categories):
        try:
            results = await search_competitor(query, max_results=3)
            for r in results:
                try:
                    text = await fetch_page_text(r["url"])
                    if text:
                        data[category].append({
                            "source": r["url"],
                            "title": r["title"],
                            "content": text[:2000],
                        })
                        sources.append(r["url"])
                except Exception:
                    continue
        except Exception:
            continue

    return {"data": data, "sources": sources}


async def fetch_page_text(url: str, timeout: float = 10.0) -> str:
    """抓取网页并提取纯文本"""
    async with httpx.AsyncClient(follow_redirects=True, timeout=timeout) as client:
        resp = await client.get(url, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()

    text = soup.get_text(separator="\n", strip=True)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)
