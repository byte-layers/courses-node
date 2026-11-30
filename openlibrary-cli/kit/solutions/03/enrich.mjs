// enrich.mjs : complète une liste de livres avec l'API search d'Open Library
import { readFileSync } from "node:fs";
import { setTimeout as sleep } from "node:timers/promises";

const BASE_URL = process.env.OPENLIBRARY_URL ?? "https://openlibrary.org";
const USER_AGENT = "byte-layers-enrich/1.0 (vous@exemple.fr)";
const PAUSE_MS = 1000;

// Une requête : le premier résultat, ou null si la recherche ne trouve rien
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
  const data = await response.json();
  return data.docs[0] ?? null;
}

// Ce qu'on garde d'un résultat, pour l'application qui importera le JSON
function toResult(title, author, doc) {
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

const path = process.argv[2];
if (!path) {
  console.error("Usage : node enrich.mjs <livres.csv>");
  process.exit(1);
}
const books = readFileSync(path, "utf8")
  .split(/\r?\n/)
  .slice(1)
  .filter((line) => line.trim() !== "")
  .map((line) => {
    const [title, author] = line.split(",").map((field) => field.trim());
    return { title, author };
  });

const results = [];
for (const [i, { title, author }] of books.entries()) {
  if (i > 0) await sleep(PAUSE_MS);
  const doc = await search(title, author);
  results.push(toResult(title, author, doc));
}
console.log(JSON.stringify(results, null, 2));
