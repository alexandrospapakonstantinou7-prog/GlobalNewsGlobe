import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { loadDaily, validateProjection } from "../src/daily.js";

function makeProjection(articleOverrides = {}) {
  return {
    schema_version: "1.0",
    articles: [
      {
        title: "A test story",
        domain: "news.example",
        published_at: "2026-12-21T10:00:00Z",
        gist: null,
        category: null,
        source_url: "https://news.example/story",
        ...articleOverrides,
      },
    ],
  };
}

describe("Phase 1 article list", () => {
  it("serves a real application entry point", () => {
    const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");

    expect(html).toContain("<title>Global News Globe</title>");
    expect(html).toContain('src="/src/main.js"');
    expect(html).toContain('id="article-list"');
  });

  it("uses a viewport suitable for the static app", () => {
    const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");

    expect(html).toContain('name="viewport"');
  });

  it("loads the generated public projection", async () => {
    const projection = {
      schema_version: "1.0",
      articles: [
        {
          title: "A test story",
          domain: "news.example",
          published_at: "2026-12-21T10:00:00Z",
          gist: "A concise test gist.",
          category: "POLITICS",
          source_url: "https://news.example/story",
        },
      ],
    };
    const fetcher = async (url) => ({
      ok: true,
      json: async () => {
        expect(url).toBe("./data/daily/latest.json");
        return projection;
      },
    });

    await expect(loadDaily(fetcher)).resolves.toEqual(projection.articles);
  });

  it("rejects malformed or unsafe projection records", () => {
    expect(() => validateProjection(makeProjection({ source_url: "javascript:alert(1)" })))
      .toThrow("invalid article");
  });

  it.each(["2026-12-21T10:00:00", "2026-02-30T10:00:00Z"])(
    "rejects invalid or timezone-naive timestamps: %s",
    (published_at) => {
      expect(() => validateProjection(makeProjection({ published_at }))).toThrow(
        "invalid article",
      );
    },
  );

  it("rejects unsupported categories", () => {
    expect(() => validateProjection(makeProjection({ category: "UNAPPROVED" }))).toThrow(
      "invalid article",
    );
  });

  it("rejects empty titles and domains", () => {
    expect(() => validateProjection(makeProjection({ title: "  " }))).toThrow(
      "invalid article",
    );
    expect(() => validateProjection(makeProjection({ domain: "" }))).toThrow(
      "invalid article",
    );
  });

  it("preserves nullable gist and category fields", () => {
    expect(validateProjection(makeProjection())).toEqual([
      expect.objectContaining({ gist: null, category: null }),
    ]);
  });

  it("rejects projection records containing non-public fields", () => {
    expect(() => validateProjection(makeProjection({ article_id: "internal" }))).toThrow(
      "invalid article",
    );
  });
});
