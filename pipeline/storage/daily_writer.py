"""Validated canonical daily output and browser-safe list projection."""

import json
import os
import tempfile
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from pipeline.validation.article_validator import validate_daily


def build_daily_document(
    *,
    run: Mapping[str, Any],
    articles: Sequence[Mapping[str, Any]],
    enrichments: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    return {
        "schema_version": "1.0",
        "run": dict(run),
        "articles": [dict(article) for article in articles],
        "enrichment": [dict(item) for item in enrichments],
    }


def write_daily(path: Path, daily: dict[str, Any]) -> None:
    validate_daily(daily)
    _write_json_atomically(path, daily)


def write_public_projection(path: Path, daily: dict[str, Any]) -> None:
    validate_daily(daily)
    enrichments = {item["article_id"]: item for item in daily["enrichment"]}
    projection = {
        "schema_version": "1.0",
        "articles": [
            {
                "title": article["title"],
                "domain": article["domain"],
                "published_at": article["published_at"],
                "gist": enrichments.get(article["article_id"], {}).get("gist"),
                "category": enrichments.get(article["article_id"], {}).get("category"),
                "source_url": article["original_url"],
            }
            for article in daily["articles"]
        ],
    }
    _write_json_atomically(path, projection)


def _write_json_atomically(path: Path, document: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            delete=False,
            suffix=".tmp",
        ) as handle:
            temporary_path = handle.name
            json.dump(document, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(temporary_path, path)
    finally:
        if temporary_path and os.path.exists(temporary_path):
            os.unlink(temporary_path)
