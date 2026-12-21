"""Application-level article and enrichment validation."""

import json
from datetime import datetime
from functools import cache, lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from pipeline.processing.normalization import article_id_for_url, normalize_url

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_DIR = ROOT / "schema"
FORMAT_CHECKER = FormatChecker()


class ArticleValidationError(ValueError):
    """Raised when a pipeline record fails its data contract."""


@lru_cache(maxsize=1)
def _schema_registry() -> Registry:
    registry = Registry()
    for schema_path in SCHEMA_DIR.glob("*.schema.json"):
        with schema_path.open(encoding="utf-8") as handle:
            schema = json.load(handle)
        registry = registry.with_resource(schema["$id"], Resource.from_contents(schema))
    return registry


@cache
def _validator(schema_name: str) -> Draft202012Validator:
    schema_path = SCHEMA_DIR / f"{schema_name}.schema.json"
    with schema_path.open(encoding="utf-8") as handle:
        schema = json.load(handle)
    return Draft202012Validator(
        schema,
        format_checker=FORMAT_CHECKER,
        registry=_schema_registry(),
    )


def _is_timezone_aware_timestamp(value: str) -> bool:
    normalized = f"{value[:-1]}+00:00" if value.endswith("Z") else value
    try:
        timestamp = datetime.fromisoformat(normalized)
    except ValueError:
        return False
    return timestamp.tzinfo is not None and timestamp.utcoffset() is not None


def validate_article(article: dict[str, Any]) -> None:
    errors = sorted(_validator("article").iter_errors(article), key=lambda error: list(error.path))
    if errors:
        raise ArticleValidationError(errors[0].message)
    for field in ("published_at", "collected_at"):
        if not _is_timezone_aware_timestamp(article[field]):
            raise ArticleValidationError(f"{field} must be a timezone-aware timestamp")
    if article["normalized_url"] != normalize_url(article["original_url"]):
        raise ArticleValidationError("normalized_url does not match the approved URL rules")
    if article["article_id"] != article_id_for_url(article["original_url"]):
        raise ArticleValidationError("article_id is not the SHA-256 of normalized_url")


def validate_enrichment(
    enrichment: dict[str, Any],
    *,
    article: dict[str, Any],
) -> None:
    errors = sorted(
        _validator("enrichment").iter_errors(enrichment), key=lambda error: list(error.path)
    )
    if errors:
        raise ArticleValidationError(errors[0].message)
    if enrichment["article_id"] != article["article_id"]:
        raise ArticleValidationError("enrichment article_id does not match its article")
    if len(enrichment["gist"].split()) > 25:
        raise ArticleValidationError("gist exceeds the 25-word limit")

    evidence = enrichment["evidence"]
    available_text = [article["title"]]
    if article["rss_description"]:
        available_text.append(article["rss_description"])
    if not any(evidence in text for text in available_text):
        raise ArticleValidationError("evidence is not an exact substring of article input")


def validate_daily(daily: dict[str, Any]) -> None:
    errors = sorted(_validator("daily").iter_errors(daily), key=lambda error: list(error.path))
    if errors:
        raise ArticleValidationError(errors[0].message)

    for article in daily["articles"]:
        validate_article(article)

    article_ids = [article["article_id"] for article in daily["articles"]]
    if len(article_ids) != len(set(article_ids)):
        raise ArticleValidationError("daily data contains duplicate article IDs")
    if daily["run"]["article_count"] != len(daily["articles"]):
        raise ArticleValidationError("run article_count does not match daily articles")
    if daily["run"]["excluded_count"] != len(daily["run"]["exclusions"]):
        raise ArticleValidationError("run excluded_count does not match exclusions")
    if daily["run"]["rejected_count"] != len(daily["run"]["rejections"]):
        raise ArticleValidationError("run rejected_count does not match rejections")

    known_ids = set(article_ids)
    enrichment_ids = [item["article_id"] for item in daily["enrichment"]]
    if len(enrichment_ids) != len(set(enrichment_ids)):
        raise ArticleValidationError("daily data contains duplicate enrichment IDs")
    if not set(enrichment_ids).issubset(known_ids):
        raise ArticleValidationError("enrichment references an unknown article")
    articles_by_id = {article["article_id"]: article for article in daily["articles"]}
    for enrichment in daily["enrichment"]:
        validate_enrichment(enrichment, article=articles_by_id[enrichment["article_id"]])
    if daily["run"]["enriched_count"] != len(enrichment_ids):
        raise ArticleValidationError("run enriched_count does not match enrichment")
    if daily["run"]["enriched_count"] + daily["run"]["rejected_count"] != len(article_ids):
        raise ArticleValidationError("run enrichment counts do not reconcile with articles")
    exclusion_ids = [item["article_id"] for item in daily["run"]["exclusions"]]
    if len(exclusion_ids) != len(set(exclusion_ids)):
        raise ArticleValidationError("daily data contains duplicate exclusion IDs")
    if set(exclusion_ids).intersection(known_ids):
        raise ArticleValidationError("excluded article is also present in canonical articles")
    rejection_ids = [item["article_id"] for item in daily["run"]["rejections"]]
    if len(rejection_ids) != len(set(rejection_ids)):
        raise ArticleValidationError("daily data contains duplicate rejection IDs")
    if not set(rejection_ids).issubset(known_ids):
        raise ArticleValidationError("rejection references an unknown article")
    if set(rejection_ids).intersection(enrichment_ids):
        raise ArticleValidationError("article has both valid enrichment and a rejection")
