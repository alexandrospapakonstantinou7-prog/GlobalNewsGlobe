import "./styles.css";
import { loadDaily } from "./daily.js";

const list = document.querySelector("#article-list");
const status = document.querySelector("#status");

function renderArticles(articles) {
  if (articles.length === 0) {
    status.textContent = "No eligible articles are available.";
    return;
  }

  const fragment = document.createDocumentFragment();
  for (const article of articles) {
    const item = document.createElement("li");
    const heading = document.createElement("h2");
    const source = document.createElement("a");
    const metadata = document.createElement("p");
    const gist = document.createElement("p");
    const category = document.createElement("p");
    const time = document.createElement("time");

    heading.textContent = article.title;
    source.href = article.source_url;
    source.target = "_blank";
    source.rel = "noopener noreferrer";
    source.textContent = "Read at source";
    time.dateTime = article.published_at;
    time.textContent = article.published_at;
    metadata.textContent = `${article.domain} · `;
    metadata.append(time);
    gist.textContent = article.gist ?? "Enrichment unavailable.";
    category.textContent = article.category ?? "Category unavailable.";

    item.append(heading, metadata, gist, category, source);
    fragment.append(item);
  }

  list.replaceChildren(fragment);
  status.textContent = `${articles.length} article${articles.length === 1 ? "" : "s"}`;
}

async function start() {
  try {
    renderArticles(await loadDaily());
  } catch (error) {
    status.textContent = "Daily data could not be loaded.";
    const message = document.createElement("p");
    message.textContent = error.message;
    list.replaceChildren(message);
  }
}

start();
