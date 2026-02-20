from typing import List
import httpx
from bs4 import BeautifulSoup


async def search_competitor(query: str, max_results: int = 5) -> List[dict]:
    """通过 DuckDuckGo HTML 版搜索，稳定可靠，无需 API Key"""
    try:
        url = "https://html.duckduckgo.com/html/"
        data = {"q": query}
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        }

        async with httpx.AsyncClient(follow_redirects=True, timeout=15.0) as client:
            resp = await client.post(url, data=data, headers=headers)
            resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")
        results = []

        for item in soup.select(".result"):
            title_tag = item.select_one(".result__title a")
            snippet_tag = item.select_one(".result__snippet")
            if title_tag:
                results.append({
                    "title": title_tag.get_text(strip=True),
                    "url": title_tag.get("href", ""),
                    "snippet": snippet_tag.get_text(strip=True) if snippet_tag else "",
                })
            if len(results) >= max_results:
                break

        return results
    except Exception as e:
        print(f"Search error: {e}")
        return []
