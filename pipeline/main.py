"""Fixture-only Phase 1 pipeline CLI; live GDELT execution is not exposed."""

import argparse
import json
import sys
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pipeline.ai.enrichment import MockEnrichmentProvider
from pipeline.collectors.gdelt import parse_gdelt_response
from pipeline.processing.deduplication import deduplicate_articles
from pipeline.processing.normalization import normalize_article
from pipeline.storage.daily_writer import (
    build_daily_document,
    write_daily,
    write_public_projection,
)
from pipeline.validation.article_validator import (
    ArticleValidationError,
    validate_article,
    validate_enrichment,
)


def _load_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def run_fixture_pipeline(
    *,
    gdelt_fixture_path: Path,
    enrichment_fixture_path: Path,
    daily_output_path: Path,
    projection_output_path: Path,
) -> dict[str, Any]:
    started_at = datetime.now(UTC)
    fixture = _load_json(gdelt_fixture_path)
    if not isinstance(fixture, dict) or not isinstance(fixture.get("response"), dict):
        raise ValueError("GDELT fixture must contain a response object")
    fixture_timestamps = fixture.get("fixture_verified_publication_timestamps", {})
    if not isinstance(fixture_timestamps, dict):
        raise ValueError("fixture_verified_publication_timestamps must be an object")

    raw_articles, exclusions = parse_gdelt_response(
        fixture["response"],
        collected_at=started_at.isoformat(),
        fixture_verified_publication_timestamps=fixture_timestamps,
    )
    articles = [normalize_article(article) for article in raw_articles]
    articles = deduplicate_articles(articles)

    for article in articles:
        validate_article(article)

    provider = MockEnrichmentProvider(_load_json(enrichment_fixture_path))
    enrichments = provider.enrich_articles(articles)
    valid_enrichments = []
    rejections = []
    articles_by_id = {article["article_id"]: article for article in articles}
    for enrichment in enrichments:
        article = articles_by_id[enrichment["article_id"]]
        try:
            validate_enrichment(enrichment, article=article)
        except ArticleValidationError:
            rejections.append({"article_id": article["article_id"], "reason": "invalid_enrichment"})
            continue
        valid_enrichments.append(enrichment)

    finished_at = datetime.now(UTC)
    run = {
        "run_id": str(uuid.uuid4()),
        "started_at": started_at.isoformat(),
        "finished_at": finished_at.isoformat(),
        "model_id": "deterministic-mock",
        "prompt_version": "mock_v1",
        "schema_version": "1.0",
        "article_count": len(articles),
        "enriched_count": len(valid_enrichments),
        "rejected_count": len(rejections),
        "rejections": rejections,
        "excluded_count": len(exclusions),
        "exclusions": exclusions,
        "failed_batches": 0,
        "status": "success",
    }
    daily = build_daily_document(run=run, articles=articles, enrichments=valid_enrichments)
    write_daily(daily_output_path, daily)
    write_public_projection(projection_output_path, daily)
    return daily


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the deterministic Phase 1 fixture pipeline; live GDELT is disabled."
    )
    parser.add_argument("--gdelt-fixture", type=Path, required=True)
    parser.add_argument("--mock-enrichment", type=Path, required=True)
    parser.add_argument("--daily-output", type=Path, required=True)
    parser.add_argument("--projection-output", type=Path, required=True)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        daily = run_fixture_pipeline(
            gdelt_fixture_path=args.gdelt_fixture,
            enrichment_fixture_path=args.mock_enrichment,
            daily_output_path=args.daily_output,
            projection_output_path=args.projection_output,
        )
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Pipeline failed: {error}", file=sys.stderr)
        return 1

    print(
        f"Pipeline complete: {daily['run']['article_count']} articles, "
        f"{daily['run']['excluded_count']} excluded, "
        f"{daily['run']['enriched_count']} enriched."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
