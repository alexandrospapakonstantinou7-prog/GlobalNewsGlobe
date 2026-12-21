"""Fixture-backed deterministic mock enrichment."""

from collections.abc import Mapping, Sequence
from typing import Any


class MockEnrichmentProvider:
    def __init__(self, fixture: Mapping[str, Mapping[str, Any]]) -> None:
        if not isinstance(fixture, Mapping):
            raise ValueError("mock enrichment fixture must be an object")
        self._fixture = fixture

    def enrich_articles(self, articles: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
        enrichments = []
        for article in articles:
            normalized_url = article["normalized_url"]
            if not isinstance(normalized_url, str) or normalized_url not in self._fixture:
                raise ValueError(f"mock enrichment fixture missing article: {normalized_url}")
            enrichment = dict(self._fixture[normalized_url])
            enrichment["article_id"] = article["article_id"]
            enrichments.append(enrichment)
        return enrichments
