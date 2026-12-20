import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schema"


def load_json(relative_path):
    with (ROOT / relative_path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


@pytest.fixture(
    params=[
        "source",
        "article",
        "enrichment",
        "daily",
        "event_registry",
    ]
)
def schema(request):
    return load_json(f"schema/{request.param}.schema.json")


def test_all_phase_zero_schemas_are_valid_json_schema(schema):
    Draft202012Validator.check_schema(schema)


def test_source_config_accepts_empty_allowlist_until_d02_is_approved():
    document = load_json("config/sources.json")
    validator = Draft202012Validator(
        load_json("schema/source.schema.json"),
        format_checker=FormatChecker(),
    )
    assert validator.is_valid(document)


def test_source_config_rejects_unknown_source_class():
    document = {
        "sources": [
            {
                "domain": "example.invalid",
                "enabled": True,
                "source_class": "PARTNER",
                "region": "GLOBAL",
                "rss_url": None,
                "ownership_group": None,
                "syndication_group": None,
                "classification_note": "test fixture",
                "reviewed_at": "2026-12-18",
            }
        ]
    }
    validator = Draft202012Validator(
        load_json("schema/source.schema.json"),
        format_checker=FormatChecker(),
    )
    errors = list(validator.iter_errors(document))
    assert errors
    assert any("PARTNER" in error.message for error in errors)


def test_enrichment_schema_accepts_prd_enum_values():
    document = {
        "article_id": f"sha256:{'0' * 64}",
        "category": "GEOPOLITICS_DEFENSE",
        "gist": "A concise report.",
        "primary_country": "TR",
        "involved_countries": ["TR", "DE"],
        "geo_scope": "BILATERAL",
        "attribution": "CLAIM",
        "event_id": None,
        "evidence": "A concise report.",
        "summary_basis": "TITLE_ONLY",
        "context_level": "MEDIUM",
    }
    validator = Draft202012Validator(
        load_json("schema/enrichment.schema.json"),
        format_checker=FormatChecker(),
    )
    assert validator.is_valid(document)


@pytest.mark.parametrize(
    "field,value",
    [
        ("category", "SPORTS"),
        ("geo_scope", "WORLD"),
        ("attribution", "VERIFIED"),
        ("summary_basis", "FULL_TEXT"),
        ("context_level", "VERY_HIGH"),
    ],
)
def test_enrichment_schema_rejects_unknown_enum_values(field, value):
    document = {
        "article_id": f"sha256:{'a' * 64}",
        "category": "POLITICS",
        "gist": "A concise report.",
        "primary_country": None,
        "involved_countries": [],
        "geo_scope": "LOCAL",
        "attribution": "FACT",
        "event_id": None,
        "evidence": "A concise report.",
        "summary_basis": "TITLE_ONLY",
        "context_level": "LOW",
    }
    document[field] = value
    validator = Draft202012Validator(
        load_json("schema/enrichment.schema.json"),
        format_checker=FormatChecker(),
    )
    assert not validator.is_valid(document)


def test_article_schema_preserves_raw_fields_and_rejects_wrong_id():
    document = {
        "article_id": "not-a-deterministic-id",
        "original_url": "https://example.invalid/story?utm_source=test",
        "normalized_url": "https://example.invalid/story",
        "title": "Example title",
        "domain": "example.invalid",
        "source_country": None,
        "language": "en",
        "published_at": "2026-12-18T10:30:00Z",
        "image_url": None,
        "rss_description": None,
        "collected_at": "2026-12-18T12:00:00Z",
    }
    validator = Draft202012Validator(
        load_json("schema/article.schema.json"),
        format_checker=FormatChecker(),
    )
    assert not validator.is_valid(document)
