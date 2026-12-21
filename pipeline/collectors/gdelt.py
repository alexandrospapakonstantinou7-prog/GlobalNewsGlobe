"""Parameterized GDELT collection with no assumed publication-date mapping."""

import re
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any

import requests
from jsonschema import FormatChecker
from jsonschema.exceptions import FormatError

from pipeline.processing.normalization import article_id_for_url

GDELT_DOC_URL = "https://api.gdeltproject.org/api/v2/doc/doc"
MISSING_PUBLICATION_TIMESTAMP = "missing_verified_publication_timestamp"
INVALID_PUBLICATION_TIMESTAMP = "invalid_verified_publication_timestamp"
DATE_TIME_FORMAT_CHECKER = FormatChecker()


class GDELTError(ValueError):
    """Raised when a GDELT response cannot be collected or parsed."""


def fetch_gdelt(
    query: str,
    *,
    max_records: int,
    sort: str,
    timespan: str,
    timeout: float,
) -> dict[str, Any]:
    if not query.strip():
        raise ValueError("query must not be empty")
    if max_records < 1:
        raise ValueError("max_records must be positive")
    if not sort.strip() or not timespan.strip():
        raise ValueError("sort and timespan must not be empty")
    if timeout <= 0:
        raise ValueError("timeout must be positive")

    response = requests.get(
        GDELT_DOC_URL,
        params={
            "query": query,
            "mode": "ArtList",
            "format": "json",
            "maxrecords": max_records,
            "sort": sort,
            "timespan": timespan,
        },
        timeout=timeout,
    )
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict) or not isinstance(payload.get("articles"), list):
        raise GDELTError("GDELT response must contain an articles array")
    return payload


def parse_gdelt_response(
    payload: Mapping[str, Any],
    *,
    collected_at: str,
    fixture_verified_publication_timestamps: Mapping[str, str] | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    records = payload.get("articles")
    if not isinstance(records, list):
        raise GDELTError("GDELT response must contain an articles array")

    verified_timestamps = fixture_verified_publication_timestamps or {}
    articles: list[dict[str, Any]] = []
    exclusions: list[dict[str, str]] = []

    for record in records:
        if not isinstance(record, dict):
            raise GDELTError("GDELT article entries must be objects")

        original_url = record.get("url")
        if not isinstance(original_url, str) or not original_url:
            raise GDELTError("GDELT article is missing a URL")

        published_at = verified_timestamps.get(original_url)
        if not published_at:
            exclusions.append(
                {
                    "article_id": article_id_for_url(original_url),
                    "reason": MISSING_PUBLICATION_TIMESTAMP,
                }
            )
            continue
        if not isinstance(published_at, str):
            exclusions.append(
                {
                    "article_id": article_id_for_url(original_url),
                    "reason": INVALID_PUBLICATION_TIMESTAMP,
                }
            )
            continue
        try:
            DATE_TIME_FORMAT_CHECKER.check(published_at, "date-time")
            normalized_timestamp = (
                f"{published_at[:-1]}+00:00" if published_at.endswith("Z") else published_at
            )
            timestamp = datetime.fromisoformat(normalized_timestamp)
        except (FormatError, ValueError):
            timestamp = None
        if timestamp is None or timestamp.tzinfo is None or timestamp.utcoffset() is None:
            exclusions.append(
                {
                    "article_id": article_id_for_url(original_url),
                    "reason": INVALID_PUBLICATION_TIMESTAMP,
                }
            )
            continue
        published_at = timestamp.astimezone(UTC).isoformat().replace("+00:00", "Z")

        language = record.get("language")
        if language == "English":
            language = "en"
        elif isinstance(language, str) and re.fullmatch(r"[A-Za-z]{2,3}", language):
            language = language.lower()
        else:
            raise GDELTError("GDELT article has no supported language value")
        title = record.get("title")
        domain = record.get("domain")
        if not isinstance(title, str) or not title.strip():
            raise GDELTError("GDELT article has no title")
        if not isinstance(domain, str) or not domain:
            raise GDELTError("GDELT article has no domain")

        source_country = record.get("sourcecountry")
        if not isinstance(source_country, str) or len(source_country) != 2:
            source_country = None
        else:
            source_country = source_country.upper()

        articles.append(
            {
                "original_url": original_url,
                "title": title,
                "domain": domain,
                "source_country": source_country,
                "language": language,
                "published_at": published_at,
                "image_url": record.get("socialimage") or None,
                "rss_description": None,
                "collected_at": collected_at,
            }
        )

    article_ids = {article_id_for_url(article["original_url"]) for article in articles}
    unique_exclusions = {}
    for exclusion in exclusions:
        if exclusion["article_id"] not in article_ids:
            unique_exclusions.setdefault(exclusion["article_id"], exclusion)
    return articles, list(unique_exclusions.values())
