import hashlib
import json
from copy import deepcopy
from pathlib import Path

import pytest
import responses
from jsonschema import Draft202012Validator

from pipeline.ai.enrichment import MockEnrichmentProvider
from pipeline.collectors.gdelt import (
    GDELT_DOC_URL,
    INVALID_PUBLICATION_TIMESTAMP,
    MISSING_PUBLICATION_TIMESTAMP,
    fetch_gdelt,
    parse_gdelt_response,
)
from pipeline.main import run_fixture_pipeline
from pipeline.processing.deduplication import deduplicate_articles
from pipeline.processing.normalization import article_id_for_url, normalize_article, normalize_url
from pipeline.storage.daily_writer import _write_json_atomically, write_public_projection
from pipeline.validation.article_validator import (
    ArticleValidationError,
    validate_daily,
    validate_enrichment,
)

ROOT = Path(__file__).resolve().parents[1]
GDELT_FIXTURE = ROOT / "tests" / "fixtures" / "gdelt_response.json"
ENRICHMENT_FIXTURE = ROOT / "tests" / "fixtures" / "mock_enrichment.json"


def load_fixture(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


@pytest.mark.parametrize(
    ("original", "expected"),
    [
        (
            "HTTPS://News.Example:443/story?utm_source=x&ID=1&gClId=y#section",
            "https://news.example/story?ID=1",
        ),
        (
            "http://News.Example:80/story?keep=a%2Fb&fbclid=x&keep=2",
            "http://news.example/story?keep=a%2Fb&keep=2",
        ),
        (
            "https://news.example:8443/story?utmX=kept&utm_campaign=drop",
            "https://news.example:8443/story?utmX=kept",
        ),
    ],
)
def test_normalization_removes_only_approved_url_parts(original, expected):
    assert normalize_url(original) == expected


def test_article_id_is_sha256_of_normalized_url_and_raw_url_is_preserved():
    original_url = "https://NEWS.example:443/story?utm_source=x&id=1#top"
    article = normalize_article({"original_url": original_url, "title": "Example"})

    assert article["original_url"] == original_url
    assert article["normalized_url"] == "https://news.example/story?id=1"
    assert article["article_id"] == article_id_for_url(original_url)
    assert article["article_id"] == (
        "sha256:" + hashlib.sha256(b"https://news.example/story?id=1").hexdigest()
    )
    assert article["article_id"].startswith("sha256:")


@pytest.mark.parametrize(
    ("original", "expected"),
    [
        ("HTTP://News.Example/story", "http://news.example/story"),
        ("hTtPs://News.Example/story", "https://news.example/story"),
    ],
)
def test_http_scheme_casing_normalizes_to_identical_urls_and_ids(original, expected):
    original_scheme, separator, remainder = original.partition("://")
    equivalent = f"{original_scheme.swapcase()}{separator}{remainder}"

    assert normalize_url(original) == normalize_url(equivalent) == expected
    assert article_id_for_url(original) == article_id_for_url(equivalent)


@pytest.mark.parametrize(
    "original",
    [
        "/relative/path",
        "https:///missing-host",
        "https://[2001:db8::1/story",
        "https://news.example:abc/story",
        "https://news.example:-1/story",
        "https://news.example:65536/story",
    ],
)
def test_normalization_rejects_invalid_urls_and_ports(original):
    with pytest.raises(ValueError):
        normalize_url(original)


@pytest.mark.parametrize(
    ("original", "expected"),
    [
        ("https://[2001:DB8::1]:443/story", "https://[2001:db8::1]/story"),
        ("http://news.example:0/story", "http://news.example:0/story"),
        ("http://news.example:65535/story", "http://news.example:65535/story"),
    ],
)
def test_normalization_handles_ipv6_and_boundary_ports(original, expected):
    assert normalize_url(original) == expected


def test_deduplication_keeps_first_record_for_normalized_url():
    first = normalize_article(
        {"original_url": "https://news.example/story?utm_source=a&id=1", "title": "First"}
    )
    second = normalize_article(
        {"original_url": "https://news.example/story?id=1&fbclid=b", "title": "Second"}
    )

    assert deduplicate_articles([first, second]) == [first]


@responses.activate
def test_gdelt_request_uses_explicit_parameters_and_returns_response():
    responses.add(
        responses.GET,
        GDELT_DOC_URL,
        json={"articles": []},
        status=200,
    )

    result = fetch_gdelt(
        "example query",
        max_records=4,
        sort="DateDesc",
        timespan="1d",
        timeout=2,
    )

    assert result == {"articles": []}
    request = responses.calls[0].request
    assert "query=example+query" in request.url
    assert "maxrecords=4" in request.url
    assert "sort=DateDesc" in request.url


def test_gdelt_parser_never_uses_seen_date_as_publication_time():
    fixture = load_fixture(GDELT_FIXTURE)
    fixture["fixture_verified_publication_timestamps"] = {}
    articles, exclusions = parse_gdelt_response(
        fixture["response"],
        collected_at="2026-12-21T12:00:00Z",
    )

    assert articles == []
    assert len(exclusions) == 2
    assert all(item["reason"] == MISSING_PUBLICATION_TIMESTAMP for item in exclusions)


def test_missing_publication_timestamp_is_recorded_without_canonical_article():
    fixture = load_fixture(GDELT_FIXTURE)
    articles, exclusions = parse_gdelt_response(
        fixture["response"],
        collected_at="2026-12-21T12:00:00Z",
        fixture_verified_publication_timestamps=fixture["fixture_verified_publication_timestamps"],
    )

    assert len(articles) == 2
    assert len(exclusions) == 1
    assert exclusions[0]["reason"] == MISSING_PUBLICATION_TIMESTAMP
    assert "published_at" not in fixture["response"]["articles"][2]


def test_verified_timestamp_is_converted_to_utc_without_using_seen_date():
    fixture = load_fixture(GDELT_FIXTURE)
    timestamps = fixture["fixture_verified_publication_timestamps"]
    timestamps[next(iter(timestamps))] = "2026-12-21T12:00:00+02:00"
    articles, _ = parse_gdelt_response(
        fixture["response"],
        collected_at="2026-12-21T12:00:00Z",
        fixture_verified_publication_timestamps=timestamps,
    )

    assert articles[0]["published_at"] == "2026-12-21T10:00:00Z"


def test_invalid_or_timezone_naive_timestamp_is_excluded():
    record = {
        "url": "https://news.example/world/no-valid-date",
        "title": "A report",
        "domain": "news.example",
        "language": "English",
        "seendate": "20261221T102000Z",
    }

    articles, exclusions = parse_gdelt_response(
        {"articles": [record]},
        collected_at="2026-12-21T12:00:00Z",
        fixture_verified_publication_timestamps={record["url"]: "2026-12-21T10:00:00"},
    )

    assert articles == []
    assert exclusions[0]["reason"] == INVALID_PUBLICATION_TIMESTAMP


def test_invalid_calendar_publication_timestamp_is_excluded():
    record = {
        "url": "https://news.example/world/invalid-calendar",
        "title": "A report",
        "domain": "news.example",
        "language": "English",
    }

    articles, exclusions = parse_gdelt_response(
        {"articles": [record]},
        collected_at="2026-12-21T12:00:00Z",
        fixture_verified_publication_timestamps={
            record["url"]: "2026-02-30T10:00:00Z",
        },
    )

    assert articles == []
    assert exclusions[0]["reason"] == INVALID_PUBLICATION_TIMESTAMP


def test_mock_provider_is_fixture_backed_and_deterministic():
    article = {
        "article_id": "sha256:" + ("a" * 64),
        "normalized_url": "https://news.example/world/story?id=1",
    }
    fixture = load_fixture(ENRICHMENT_FIXTURE)
    provider = MockEnrichmentProvider(fixture)
    article_before = deepcopy(article)

    first = provider.enrich_articles([article])
    second = provider.enrich_articles([article])

    assert first == second
    assert first[0]["article_id"] == article["article_id"]
    assert article == article_before


def test_enrichment_validation_checks_evidence_and_gist_word_limit():
    fixture = load_fixture(ENRICHMENT_FIXTURE)
    article = {
        "article_id": "sha256:" + ("a" * 64),
        "title": "Coastal agreement signed by two countries",
        "rss_description": None,
    }
    enrichment = deepcopy(fixture["https://news.example/world/story?id=1"])
    enrichment["article_id"] = article["article_id"]

    validate_enrichment(enrichment, article=article)

    enrichment["evidence"] = "Not in the article"
    with pytest.raises(ArticleValidationError, match="evidence"):
        validate_enrichment(enrichment, article=article)

    enrichment["evidence"] = article["title"]
    enrichment["gist"] = "word " * 26
    with pytest.raises(ArticleValidationError, match="25-word"):
        validate_enrichment(enrichment, article=article)


def test_fixture_pipeline_writes_canonical_data_and_safe_projection(tmp_path):
    daily_path = tmp_path / "daily.json"
    projection_path = tmp_path / "public" / "latest.json"

    daily = run_fixture_pipeline(
        gdelt_fixture_path=GDELT_FIXTURE,
        enrichment_fixture_path=ENRICHMENT_FIXTURE,
        daily_output_path=daily_path,
        projection_output_path=projection_path,
    )

    assert daily["run"]["article_count"] == 1
    assert daily["run"]["enriched_count"] == 1
    assert daily["run"]["excluded_count"] == 1
    assert daily["run"]["exclusions"][0]["reason"] == MISSING_PUBLICATION_TIMESTAMP
    assert len(daily["articles"]) == 1
    assert len(daily["enrichment"]) == 1
    Draft202012Validator.check_schema(load_fixture(ROOT / "schema" / "daily.schema.json"))

    stored_daily = json.loads(daily_path.read_text(encoding="utf-8"))
    assert stored_daily["articles"][0]["original_url"] == (
        "https://NEWS.example:443/world/story?utm_source=feed&id=1#top"
    )
    assert stored_daily["articles"][0]["published_at"] == "2026-12-21T10:00:00Z"
    assert stored_daily["articles"][0]["title"] == "Coastal agreement signed by two countries"
    assert stored_daily["articles"][0]["domain"] == "news.example"

    projection = json.loads(projection_path.read_text(encoding="utf-8"))
    assert projection["articles"] == [
        {
            "title": "Coastal agreement signed by two countries",
            "domain": "news.example",
            "published_at": "2026-12-21T10:00:00Z",
            "gist": "Two countries sign a coastal agreement.",
            "category": "POLITICS",
            "source_url": "https://NEWS.example:443/world/story?utm_source=feed&id=1#top",
        }
    ]
    assert "rss_description" not in json.dumps(projection)
    assert "article_id" not in json.dumps(projection)


@pytest.mark.parametrize(
    ("field", "invalid_value"),
    [
        ("published_at", "2026-02-30T10:00:00Z"),
        ("published_at", "2026-12-21T10:00:00"),
        ("collected_at", "not-a-timestamp"),
        ("collected_at", "2026-12-21T10:00:00"),
    ],
)
def test_article_validation_rejects_invalid_or_naive_timestamps(tmp_path, field, invalid_value):
    daily = run_fixture_pipeline(
        gdelt_fixture_path=GDELT_FIXTURE,
        enrichment_fixture_path=ENRICHMENT_FIXTURE,
        daily_output_path=tmp_path / "daily.json",
        projection_output_path=tmp_path / "latest.json",
    )
    daily["articles"][0][field] = invalid_value

    with pytest.raises(ArticleValidationError):
        validate_daily(daily)


def test_non_utc_offset_publication_timestamp_is_normalized_to_utc():
    fixture = load_fixture(GDELT_FIXTURE)
    first_url = next(iter(fixture["fixture_verified_publication_timestamps"]))
    fixture["fixture_verified_publication_timestamps"][first_url] = "2026-12-21T12:00:00+02:00"

    articles, _ = parse_gdelt_response(
        fixture["response"],
        collected_at="2026-12-21T12:00:00Z",
        fixture_verified_publication_timestamps=fixture["fixture_verified_publication_timestamps"],
    )

    assert articles[0]["published_at"] == "2026-12-21T10:00:00Z"


@pytest.mark.parametrize(
    ("collection", "mutator"),
    [
        ("articles", lambda record: record.update(title="")),
        ("enrichment", lambda record: record.update(gist="")),
        ("enrichment", lambda record: record.update(event_id="")),
    ],
)
def test_daily_schema_rejects_invalid_article_and_enrichment_items(tmp_path, collection, mutator):
    daily = run_fixture_pipeline(
        gdelt_fixture_path=GDELT_FIXTURE,
        enrichment_fixture_path=ENRICHMENT_FIXTURE,
        daily_output_path=tmp_path / "daily.json",
        projection_output_path=tmp_path / "latest.json",
    )
    mutator(daily[collection][0])

    with pytest.raises(ArticleValidationError):
        validate_daily(daily)


def test_fixture_pipeline_is_repeatable_without_accumulating_duplicates(tmp_path, monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    daily_path = tmp_path / "daily.json"
    projection_path = tmp_path / "latest.json"

    first = run_fixture_pipeline(
        gdelt_fixture_path=GDELT_FIXTURE,
        enrichment_fixture_path=ENRICHMENT_FIXTURE,
        daily_output_path=daily_path,
        projection_output_path=projection_path,
    )
    second = run_fixture_pipeline(
        gdelt_fixture_path=GDELT_FIXTURE,
        enrichment_fixture_path=ENRICHMENT_FIXTURE,
        daily_output_path=daily_path,
        projection_output_path=projection_path,
    )

    assert len(first["articles"]) == len(second["articles"]) == 1
    assert first["articles"][0]["article_id"] == second["articles"][0]["article_id"]
    assert len(second["enrichment"]) == 1
    assert second["run"]["excluded_count"] == 1


def test_invalid_enrichment_keeps_raw_article(tmp_path):
    invalid_fixture = load_fixture(ENRICHMENT_FIXTURE)
    invalid_fixture["https://news.example/world/story?id=1"]["category"] = "UNKNOWN"
    invalid_fixture_path = tmp_path / "invalid-enrichment.json"
    invalid_fixture_path.write_text(json.dumps(invalid_fixture), encoding="utf-8")

    daily = run_fixture_pipeline(
        gdelt_fixture_path=GDELT_FIXTURE,
        enrichment_fixture_path=invalid_fixture_path,
        daily_output_path=tmp_path / "daily.json",
        projection_output_path=tmp_path / "latest.json",
    )

    assert len(daily["articles"]) == 1
    assert daily["run"]["rejected_count"] == 1
    assert daily["run"]["rejections"] == [
        {
            "article_id": daily["articles"][0]["article_id"],
            "reason": "invalid_enrichment",
        }
    ]
    assert daily["enrichment"] == []


def test_projection_contains_no_internal_or_raw_description_fields(tmp_path):
    daily = run_fixture_pipeline(
        gdelt_fixture_path=GDELT_FIXTURE,
        enrichment_fixture_path=ENRICHMENT_FIXTURE,
        daily_output_path=tmp_path / "daily.json",
        projection_output_path=tmp_path / "generated.json",
    )
    daily["articles"][0]["rss_description"] = "Unpublished raw description"
    projection_path = tmp_path / "latest.json"

    write_public_projection(projection_path, daily)

    projection = json.loads(projection_path.read_text(encoding="utf-8"))
    assert "Unpublished raw description" not in json.dumps(projection)
    assert set(projection["articles"][0]) == {
        "title",
        "domain",
        "published_at",
        "gist",
        "category",
        "source_url",
    }


def test_invalid_daily_document_is_rejected_before_projection_write(tmp_path):
    daily = run_fixture_pipeline(
        gdelt_fixture_path=GDELT_FIXTURE,
        enrichment_fixture_path=ENRICHMENT_FIXTURE,
        daily_output_path=tmp_path / "daily.json",
        projection_output_path=tmp_path / "generated.json",
    )
    daily["articles"][0]["title"] = ""
    projection_path = tmp_path / "latest.json"

    with pytest.raises(ArticleValidationError):
        write_public_projection(projection_path, daily)

    assert not projection_path.exists()


def test_atomic_json_write_produces_valid_json(tmp_path):
    output_path = tmp_path / "nested" / "daily.json"

    _write_json_atomically(output_path, {"articles": [{"title": "A story"}]})

    assert json.loads(output_path.read_text(encoding="utf-8")) == {
        "articles": [{"title": "A story"}]
    }
    assert list(output_path.parent.iterdir()) == [output_path]


def test_atomic_json_write_cleans_temporary_file_after_serialization_failure(tmp_path):
    output_path = tmp_path / "daily.json"

    with pytest.raises(TypeError):
        _write_json_atomically(output_path, {"not_serializable": object()})

    assert not output_path.exists()
    assert list(tmp_path.iterdir()) == []


def test_atomic_json_write_preserves_destination_and_cleans_temp_after_replace_failure(
    tmp_path, monkeypatch
):
    output_path = tmp_path / "daily.json"
    output_path.write_text('{"existing": true}\n', encoding="utf-8")

    def fail_replace(source, destination):
        raise OSError("replacement failed")

    monkeypatch.setattr("pipeline.storage.daily_writer.os.replace", fail_replace)
    with pytest.raises(OSError, match="replacement failed"):
        _write_json_atomically(output_path, {"replacement": True})

    assert output_path.read_text(encoding="utf-8") == '{"existing": true}\n'
    assert list(tmp_path.iterdir()) == [output_path]
