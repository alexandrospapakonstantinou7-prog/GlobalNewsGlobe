# Project Brief — Global News Globe

## Product

Personal global-news monitoring application. The primary information object is an event; multiple articles from independent sources can be linked to one event.

## User value

Explore current events geographically and thematically, inspect country-level coverage, understand cross-country impact, and open original reporting sources.

## MVP

- Daily GDELT collection with approved domain whitelist.
- RSS snippets as supplementary context, matched by normalized URL.
- AI enrichment with strict schema/evidence checks.
- Persistent Event Registry and stable event IDs.
- Daily JSON, 7d/30d windows, manifest.
- Static frontend with list, filters, country search/panel and 3D Globe.gl.
- GitHub Actions automation and GitHub Pages hosting.

## Non-goals

No accounts/auth, user profiles, server backend, external DB, notifications, payment, full article scraping, multi-user preferences, or advanced AI analysis in MVP.

## Product semantics

Reliability indicators represent source coverage/cross-checking, not objective truth. `FACT`, `CLAIM` and `OPINION` must remain distinct. The country of a publisher is not the same as the country involved in the event.

D-07 retention, D-08/D-09 country mapping, D-10 Python scoring location, D-11 public repository, D-12 same-workflow deployment and D-14 list-first fallback are DECIDED baseline.

The provider/model, final source whitelist, GDELT live limits, D-05/D-06 scoring rules and D-13 quota/cost ceiling remain unresolved until their registered criteria are satisfied.

## Current status

Documentation only. No implementation has started. Read `MEMORY.md` and `docs/DECISIONS.md` before planning any code.
