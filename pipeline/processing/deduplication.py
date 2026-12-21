"""Stable first-record-wins deduplication by normalized URL."""

from collections.abc import Iterable


def deduplicate_articles(articles: Iterable[dict[str, object]]) -> list[dict[str, object]]:
    unique_articles: dict[str, dict[str, object]] = {}
    for article in articles:
        normalized_url = article.get("normalized_url")
        if not isinstance(normalized_url, str) or not normalized_url:
            raise ValueError("each article must have a normalized_url")
        unique_articles.setdefault(normalized_url, article)
    return list(unique_articles.values())
