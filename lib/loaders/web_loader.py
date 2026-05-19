"""Web page loader.

Fetches a URL and extracts readable text. Two things this does that a naive
`requests.get().text` does not:

  - Strips script/style/nav/footer boilerplate so chunks aren't polluted with
    cookie banners and menus.
  - Sets a real User-Agent — many sites 403 the default httpx one.

What it deliberately does *not* do: render JavaScript. Single-page apps return
an empty shell. For those, use Playwright behind this same `Document` return
type. Always check `robots.txt` and the site's terms before scraping a
client's competitors or third-party content.
"""

from __future__ import annotations

import httpx

from . import Document

_UA = "Mozilla/5.0 (compatible; AISolutionsBot/0.1; +https://example.com/bot)"
_STRIP = {"script", "style", "nav", "footer", "header", "aside", "noscript"}


def load_web(url: str, *, timeout: float = 20.0) -> list[Document]:
    """Fetch `url` and return its readable text as a single `Document`."""
    from bs4 import BeautifulSoup

    resp = httpx.get(url, headers={"User-Agent": _UA}, timeout=timeout,
                     follow_redirects=True)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(list(_STRIP)):
        tag.decompose()

    text = "\n".join(line for line in soup.get_text("\n").splitlines() if line.strip())
    title = soup.title.string.strip() if soup.title and soup.title.string else url

    return [Document(
        content=text,
        source=url,
        metadata={"title": title, "status_code": resp.status_code,
                  "content_type": resp.headers.get("content-type", "")},
    )]
