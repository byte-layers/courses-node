// enricher.mjs : écoute « parsed », interroge Open Library, émet « enriched »
import { setTimeout as sleep } from "node:timers/promises";

const BASE_URL = process.env.OPENLIBRARY_URL ?? "https://openlibrary.org";
const USER_AGENT = "byte-layers-inbox/1.0 (vous@exemple.fr)";
const PAUSE_MS = 1000;

async function search(title, author) {
  const params = new URLSearchParams({
    title,
    author,
    fields: "key,title,author_name,first_publish_year,isbn",
    limit: "1",
  });
  const response = await fetch(`${BASE_URL}/search.json?${params}`, {
    headers: { "User-Agent": USER_AGENT },
    signal: AbortSignal.timeout(15_000),
  });
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return (await response.json()).docs[0] ?? null;
}

function toResult({ title, author }, doc) {
  if (!doc) return { title, author, found: false };
  return {
    title,
    author,
    found: true,
    matchedTitle: doc.title,
    workKey: doc.key,
    firstPublishYear: doc.first_publish_year ?? null,
    isbn: doc.isbn?.[0] ?? null,
  };
}

export function startEnricher(bus) {
  bus.on("parsed", async ({ file, books }) => {
    const results = [];
    for (const [i, book] of books.entries()) {
      if (i > 0) await sleep(PAUSE_MS);
      try {
        results.push(toResult(book, await search(book.title, book.author)));
      } catch (error) {
        bus.emit("error", new Error(`${file} : « ${book.title} » (${error.cause?.code ?? error.message})`));
      }
    }
    bus.emit("enriched", { file, books: results });
  });
}
