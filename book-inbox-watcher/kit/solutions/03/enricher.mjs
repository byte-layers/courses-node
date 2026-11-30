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
  let queue = Promise.resolve();
  let first = true;
  bus.on("parsed", ({ file, books }) => {
    // Une seule file d'attente pour tous les fichiers : une requête à la fois
    queue = queue.then(async () => {
      const results = [];
      for (const book of books) {
        if (!first) await sleep(PAUSE_MS);
        first = false;
        try {
          results.push(toResult(book, await search(book.title, book.author)));
        } catch (error) {
          bus.emit("error", new Error(`${file} : « ${book.title} » (${error.cause?.code ?? error.message})`));
        }
      }
      bus.emit("enriched", { file, books: results });
    });
  });
}
