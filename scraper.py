"""
scraper.py
Scrapes webpage content using requests + BeautifulSoup.
Cleans and extracts only meaningful text — removes nav, ads, scripts.
"""

import requests
from bs4 import BeautifulSoup
import re


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

# Tags that usually contain noise, not content
NOISE_TAGS = [
    "script", "style", "nav", "footer", "header",
    "aside", "form", "button", "iframe", "noscript",
    "advertisement", "cookie", "popup"
]


def scrape_webpage(url: str, max_chars: int = 8000) -> dict:
    """
    Scrape and clean text from a URL.
    Returns: { title, text, word_count, error }
    """
    result = {"title": "", "text": "", "word_count": 0, "error": None}

    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
    except requests.exceptions.Timeout:
        result["error"] = "Request timed out. Try again."
        return result
    except requests.exceptions.ConnectionError:
        result["error"] = "Could not connect. Check the URL."
        return result
    except requests.exceptions.HTTPError as e:
        result["error"] = f"HTTP error: {e}"
        return result
    except Exception as e:
        result["error"] = str(e)
        return result

    try:
        soup = BeautifulSoup(response.text, "html.parser")

        # Extract title
        title_tag = soup.find("title")
        result["title"] = title_tag.get_text(strip=True) if title_tag else "Untitled"

        # Remove noise tags
        for tag in soup(NOISE_TAGS):
            tag.decompose()

        # Try to find the main content area first
        main_content = (
            soup.find("article") or
            soup.find("main") or
            soup.find(attrs={"role": "main"}) or
            soup.find("div", class_=re.compile(r"content|article|post|body", re.I)) or
            soup.find("body")
        )

        if main_content:
            # Extract paragraphs
            paragraphs = main_content.find_all(["p", "h1", "h2", "h3", "h4", "li"])
            text_parts = []
            for p in paragraphs:
                t = p.get_text(separator=" ", strip=True)
                if len(t) > 30:  # skip very short fragments
                    text_parts.append(t)
            text = "\n\n".join(text_parts)
        else:
            text = soup.get_text(separator="\n", strip=True)

        # Clean whitespace
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = re.sub(r" {2,}", " ", text)
        text = text.strip()

        # Truncate to max_chars for LLM context
        if len(text) > max_chars:
            text = text[:max_chars] + "..."

        result["text"] = text
        result["word_count"] = len(text.split())

    except Exception as e:
        result["error"] = f"Parsing error: {str(e)}"

    return result
