import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

describe("Phase 0 frontend scaffold", () => {
  it("serves a real application entry point", () => {
    const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");

    expect(html).toContain("<title>Global News Globe</title>");
    expect(html).toContain('src="/src/main.js"');
  });

  it("uses a viewport suitable for the documented static app", () => {
    const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");

    expect(html).toContain('name="viewport"');
  });
});
