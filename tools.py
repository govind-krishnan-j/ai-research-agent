from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup
from ddgs import DDGS


def web_search(query: str, num_results: int = 5) -> list[str]:
    """Return absolute HTTP(S) links from the search results."""
    urls = []
    try:
        with DDGS() as ddgs:
            results = ddgs.text(query, max_results=num_results)
            for r in results:
                url = r.get("href")
                if not isinstance(url, str):
                    continue
                try:
                    parsed = urlsplit(url)
                except ValueError:
                    continue
                if parsed.scheme in ("http", "https") and parsed.hostname:
                    urls.append(url)
        return urls
    except Exception as e:
        return []


def read_page(url: str, **kwargs) -> str:
    """Fetch a webpage and return clean readable text."""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        text = soup.get_text(separator=" ", strip=True)

        if len(text) < 100:
            return "Page content could not be extracted (possibly JavaScript-rendered)."

        return text[:6000]

    except Exception as e:
        return f"Could not read page: {str(e)}"
