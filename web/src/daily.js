const DEFAULT_DATA_URL = "./data/daily/latest.json";
const CATEGORIES = new Set([
  "POLITICS",
  "GEOPOLITICS_DEFENSE",
  "ECONOMY_MARKETS",
  "ENERGY",
  "TECHNOLOGY",
  "CLIMATE_ENVIRONMENT",
  "SOCIETY",
  "OTHER",
]);
const PROJECTION_FIELDS = new Set([
  "title",
  "domain",
  "published_at",
  "gist",
  "category",
  "source_url",
]);

function isHttpUrl(value) {
  try {
    if (typeof value !== "string" || !value.trim()) {
      return false;
    }
    const url = new URL(value);
    return url.protocol === "https:" || url.protocol === "http:";
  } catch {
    return false;
  }
}

function isTimezoneAwareTimestamp(value) {
  const match =
    typeof value === "string" &&
    /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.\d+)?(Z|[+-]\d{2}:\d{2})$/.exec(
      value,
    );
  if (!match) {
    return false;
  }

  const [, yearText, monthText, dayText, hourText, minuteText, secondText, offset] = match;
  const year = Number(yearText);
  const month = Number(monthText);
  const day = Number(dayText);
  const hour = Number(hourText);
  const minute = Number(minuteText);
  const second = Number(secondText);
  const daysInMonth = [
    31,
    year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0) ? 29 : 28,
    31,
    30,
    31,
    30,
    31,
    31,
    30,
    31,
    30,
    31,
  ];

  if (
    month < 1 ||
    month > 12 ||
    day < 1 ||
    day > daysInMonth[month - 1] ||
    hour > 23 ||
    minute > 59 ||
    second > 59 ||
    !Number.isFinite(Date.parse(value))
  ) {
    return false;
  }

  if (offset !== "Z") {
    const offsetHours = Number(offset.slice(1, 3));
    const offsetMinutes = Number(offset.slice(4, 6));
    if (offsetHours > 23 || offsetMinutes > 59) {
      return false;
    }
  }
  return true;
}

export function validateProjection(document) {
  if (
    !document ||
    document.schema_version !== "1.0" ||
    !Array.isArray(document.articles) ||
    Object.keys(document).some((key) => !["schema_version", "articles"].includes(key))
  ) {
    throw new TypeError("Daily data has an invalid structure.");
  }

  for (const article of document.articles) {
    if (
      !article ||
      typeof article !== "object" ||
      Object.keys(article).length !== PROJECTION_FIELDS.size ||
      Object.keys(article).some((key) => !PROJECTION_FIELDS.has(key)) ||
      typeof article.title !== "string" ||
      !article.title.trim() ||
      typeof article.domain !== "string" ||
      !article.domain.trim() ||
      !isTimezoneAwareTimestamp(article.published_at) ||
      !isHttpUrl(article.source_url) ||
      (article.gist !== null && typeof article.gist !== "string") ||
      (article.category !== null && !CATEGORIES.has(article.category))
    ) {
      throw new TypeError("Daily data contains an invalid article.");
    }
  }

  return document.articles;
}

export async function loadDaily(fetcher = fetch, dataUrl = DEFAULT_DATA_URL) {
  const response = await fetcher(dataUrl);
  if (!response.ok) {
    throw new Error(`Could not load daily data (HTTP ${response.status}).`);
  }
  const document = await response.json();
  return validateProjection(document);
}
