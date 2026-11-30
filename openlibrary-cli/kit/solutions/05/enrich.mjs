// enrich.mjs : complète une liste de livres avec l'API search d'Open Library
import { readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { join } from "node:path";
import { createHash } from "node:crypto";
import { setTimeout as sleep } from "node:timers/promises";

const BASE_URL = process.env.OPENLIBRARY_URL ?? "https://openlibrary.org";
const USER_AGENT = "byte-layers-enrich/1.0 (vous@exemple.fr)";
const CACHE_DIR = join(import.meta.dirname, "cache");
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

function cachePath(title, author) {
  const key = createHash("sha1").update(`${title}|${author}`.toLowerCase()).digest("hex");
  return join(CACHE_DIR, `${key}.json`);
}

// Le cache d'abord ; sinon une requête, après une pause si ce n'est pas la première
async function lookup(title, author, stats) {
  const file = cachePath(title, author);
  if (existsSync(file)) {
    stats.cached++;
    return JSON.parse(readFileSync(file, "utf8"));
  }
  if (stats.requests > 0) await sleep(PAUSE_MS);
  stats.requests++;
  const doc = await search(title, author);
  mkdirSync(CACHE_DIR, { recursive: true });
  writeFileSync(file, JSON.stringify(doc));
  return doc;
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

const stats = { requests: 0, cached: 0, found: 0, missing: 0, errors: 0 };
const results = [];
for (const { title, author } of books) {
  let doc;
  try {
    doc = await lookup(title, author, stats);
  } catch (error) {
    stats.errors++;
    console.error(`  erreur : « ${title} » (${error.cause?.code ?? error.message})`);
    continue;
  }
  if (doc) {
    stats.found++;
  } else {
    stats.missing++;
    console.error(`  introuvable : « ${title} »`);
  }
  results.push(toResult(title, author, doc));
}

console.log(JSON.stringify(results, null, 2));
console.error(
  `${books.length} livres : ${stats.found} trouvés, ${stats.missing} introuvable(s), ${stats.errors} erreur(s) ; ` +
    `${stats.requests} requête(s), ${stats.cached} depuis le cache`,
);
process.exit(stats.errors > 0 ? 1 : 0);
