import re
import time
from pathlib import Path
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup
from markdownify import markdownify

from app.rag.ingestion.source import CP_ALGORITHMS_SOURCES


OUTPUT_DIR = Path("app/rag/knowledgebase/cp_algorithms")

BASE_DOMAIN = "cp-algorithms.com"

HEADERS = {
    "User-Agent": "AceCodeRAG/1.0 (educational research crawler)"
}


def extract_page(html: str):
    soup = BeautifulSoup(html, "html.parser")

    # Locate the main page content.
    content = (
        soup.select_one("main")
        or soup.select_one("article")
        or soup.body
    )

    if content is None:
        raise ValueError("Could not locate page content")

    # Remove navigation and irrelevant elements.
    for element in content.select(
        "nav, footer, script, style, "
        "aside, .md-sidebar, .md-header, "
        ".md-footer, .md-search"
    ):
        element.decompose()

    title_tag = content.find("h1")
    title = title_tag.get_text(" ", strip=True) if title_tag else "Untitled"

    markdown = markdownify(
        str(content),
        heading_style="ATX",
        bullets="-",
    )

    return title, markdown.strip()


def crawl_page(client: httpx.Client, source: dict):
    url = source["url"]

    # Restrict requests to the expected domain.
    parsed_url = urlparse(url)

    if parsed_url.netloc != BASE_DOMAIN:
        raise ValueError(f"External URL rejected: {url}")

    response = client.get(url)
    response.raise_for_status()

    title, content = extract_page(response.text)

    if not content:
        raise ValueError(f"No content extracted from {url}")

    return {
        "title": title,
        "content": content,
        "url": url,
        "category": source["category"],
    }


def save_document(document: dict):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    slug = Path(urlparse(document["url"]).path).stem

    # Keep metadata and source attribution with the content.
    markdown = f"""---
title: "{document['title']}"
source: "CP-Algorithms"
source_url: "{document['url']}"
category: "{document['category']}"
license: "CC BY-SA 4.0"
---

# {document['title']}

Source: {document['url']}

Original content from CP-Algorithms, licensed under
CC BY-SA 4.0. Extracted and converted to Markdown by AceCode.

---

{document['content']}
"""

    file_path = OUTPUT_DIR / f"{slug}.md"
    file_path.write_text(markdown, encoding="utf-8")

    return file_path


def run_crawler():
    successful = 0

    with httpx.Client(
        headers=HEADERS,
        timeout=30.0,
        follow_redirects=True,
    ) as client:

        for source in CP_ALGORITHMS_SOURCES:
            try:
                print(f"\nFetching: {source['url']}")

                document = crawl_page(client, source)
                file_path = save_document(document)

                print(f"Saved: {file_path}")
                print(f"Title: {document['title']}")

                successful += 1

            except Exception as error:
                print(f"Failed: {source['url']}")
                print(f"Reason: {error}")

            # Be polite to the website.
            time.sleep(1)

    print(f"\nCompleted: {successful}/{len(CP_ALGORITHMS_SOURCES)} pages")


if __name__ == "__main__":
    run_crawler()
