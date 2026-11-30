---
title: "04 - Un cache sur le disque"
description: "Garder chaque réponse dans un fichier du dossier cache/, nommé d'après une empreinte du titre et de l'auteur, la relire au lieu de refaire la requête, ne faire la pause qu'avant une vraie requête, et compter sur stderr les requêtes et les réponses venues du cache."
---

Open Library le demande : mettre les réponses en cache dès que possible. Un **cache** garde une réponse déjà reçue pour la resservir au lieu de redemander. Ici, il sera sur le disque, pour survivre d'une exécution à l'autre.

## 04.1 - Relire la réponse au lieu de redemander

<!-- goal: implement -->

Chaque réponse est gardée dans un fichier JSON du dossier `cache/`, à côté de `enrich.mjs`. Il faut un nom de fichier par recherche, sans espaces ni accents, toujours le même pour le même titre et le même auteur : une **empreinte** (*hash*) les fournit. `createHash("sha1")`, du module `node:crypto`, transforme n'importe quel texte en 40 caractères hexadécimaux, toujours les mêmes pour le même texte. On la calcule sur `titre|auteur` en minuscules, pour que *Dune* et *dune* tombent sur le même fichier.

| Ce que fait `lookup(title, author, stats)` | Détail |
|---|---|
| calcule le chemin du fichier de cache | `cache/<empreinte>.json`, avec `import.meta.dirname`, le dossier du script |
| si le fichier existe, le relit et le rend | `stats.cached++`, **sans pause** : rien n'est demandé au service |
| sinon, fait la pause (sauf avant la toute première requête), puis la requête | `stats.requests++` |
| écrit la réponse dans le fichier, puis la rend | `mkdirSync(…, { recursive: true })` crée `cache/` s'il manque ; une réponse vide (`null`) se garde aussi |

🚧 **À écrire** : dans `enrich.mjs`, une fonction `lookup` qui suit le tableau, avec **`createHash`**, `existsSync`, `readFileSync`, `writeFileSync` et `mkdirSync`. Dans la boucle, appelez `lookup` au lieu de `search` : la pause a déménagé dans `lookup`. Après le JSON, écrivez sur stderr une ligne comme `8 livres : 7 requête(s), 1 depuis le cache`.

📖 [`crypto.createHash`](https://nodejs.org/api/crypto.html#cryptocreatehashalgorithm-options) · [`import.meta.dirname`](https://nodejs.org/api/esm.html#importmetadirname) · [`fs.existsSync`](https://nodejs.org/api/fs.html#fsexistssyncpath) · [`fs.mkdirSync` et l'option `recursive`](https://nodejs.org/api/fs.html#fsmkdirsyncpath-options)

```hint
`createHash("sha1").update(`${title}|${author}`.toLowerCase()).digest("hex")` donne l'empreinte. La pause ne dépend plus du rang du livre mais du nombre de vraies requêtes déjà faites : `if (stats.requests > 0) await sleep(PAUSE_MS);`. `JSON.stringify(null)` écrit `null`, et `JSON.parse("null")` le relit.
```

Le contrôle vide le cache, lance votre outil deux fois de suite contre la copie locale, environ 7 secondes, et compte les requêtes reçues à chaque passage.

```verify
cd ~/byte-layers/node/openlibrary-enrich 2>/dev/null && [ -f tools/fake-openlibrary.mjs ] && [ -f books.csv ] || { echo "Les fichiers de l'étape 01 manquent dans ~/byte-layers/node/openlibrary-enrich : jouez l'étape 01."; exit 1; }
[ -f enrich.mjs ] || { echo "Il n'y a pas de enrich.mjs : commencez par l'étape 02."; exit 1; }
rm -rf cache; rm -f /tmp/ol-journal.txt
node tools/fake-openlibrary.mjs 3025 /tmp/ol-journal.txt 2>/dev/null & server=$!
trap 'kill $server 2>/dev/null; rm -rf ~/byte-layers/node/openlibrary-enrich/cache' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null http://127.0.0.1:3025/ && break; sleep 0.3; done
kill -0 $server 2>/dev/null || { echo "La copie locale de l'API n'a pas démarré : le port 3025 est peut-être pris par un autre programme."; exit 1; }
export OPENLIBRARY_URL=http://127.0.0.1:3025
count() { grep -c '"title":"[^"]' /tmp/ol-journal.txt; }
node enrich.mjs books.csv > /tmp/ol-out.json 2>/tmp/ol-err.txt || { echo "L'outil sort en erreur sur books.csv :"; head -5 /tmp/ol-err.txt; exit 1; }
first=$(count)
[ "$first" -eq 7 ] || { echo "Premier passage, cache vide : attendu 7 requêtes (Dune, en double, vient du cache la seconde fois), trouvé $first."; exit 1; }
[ -d cache ] && [ "$(ls cache | wc -l | tr -d ' ')" -eq 7 ] || { echo "Après le premier passage, cache/ doit contenir 7 fichiers, un par recherche différente, à côté de enrich.mjs."; exit 1; }
start=$(date +%s)
node enrich.mjs books.csv > /tmp/ol-out2.json 2>/tmp/ol-err2.txt || { echo "Le second passage sort en erreur :"; head -5 /tmp/ol-err2.txt; exit 1; }
second=$(( $(count) - first ))
[ "$second" -eq 0 ] || { echo "Second passage : attendu 0 requête, tout vient du cache ; trouvé $second."; exit 1; }
[ $(( $(date +%s) - start )) -lt 3 ] || { echo "Le second passage prend plusieurs secondes : la pause ne doit se faire qu'avant une vraie requête."; exit 1; }
cmp -s /tmp/ol-out.json /tmp/ol-out2.json || { echo "Les deux passages doivent écrire le même JSON."; exit 1; }
tail -1 /tmp/ol-err2.txt | grep -q "0 requête" && tail -1 /tmp/ol-err2.txt | grep -q "8 depuis le cache" || { echo "La dernière ligne de stderr doit compter les requêtes et le cache, par exemple « 8 livres : 0 requête(s), 8 depuis le cache » ; trouvé : $(tail -1 /tmp/ol-err2.txt)"; exit 1; }
echo "Le cache sert : 7 requêtes au premier passage, 0 au second."
```

````solution
`enrich.mjs` :

```javascript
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

const stats = { requests: 0, cached: 0 };
const results = [];
for (const { title, author } of books) {
  const doc = await lookup(title, author, stats);
  results.push(toResult(title, author, doc));
}
console.log(JSON.stringify(results, null, 2));
console.error(`${books.length} livres : ${stats.requests} requête(s), ${stats.cached} depuis le cache`);
```

Pour écrire ce fichier d'un coup depuis le terminal, ce bloc le remplace par la solution :

```bash
cat > ~/byte-layers/node/openlibrary-enrich/enrich.mjs <<'EOF'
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

const stats = { requests: 0, cached: 0 };
const results = [];
for (const { title, author } of books) {
  const doc = await lookup(title, author, stats);
  results.push(toResult(title, author, doc));
}
console.log(JSON.stringify(results, null, 2));
console.error(`${books.length} livres : ${stats.requests} requête(s), ${stats.cached} depuis le cache`);
EOF
```
````

## 04.2 - Deux passages, le second sans réseau

<!-- goal: run, observe -->

Videz le cache, puis lancez l'outil une première fois contre la copie locale.

```exec
cd ~/byte-layers/node/openlibrary-enrich && rm -rf cache && bash tools/with-fake.sh node enrich.mjs books.csv > out.json
```

Relancez-le aussitôt, puis listez le dossier du cache.

```exec
cd ~/byte-layers/node/openlibrary-enrich && bash tools/with-fake.sh node enrich.mjs books.csv > out.json && ls cache
```

Les deux blocs affichent leur ligne de bilan ; le second liste ensuite les fichiers du cache, nommés par leur empreinte :

```text
8 livres : 7 requête(s), 1 depuis le cache
8 livres : 0 requête(s), 8 depuis le cache
29afbe693040cd9ea91a904e22141d75d7e2e4e8.json
2da632870a607908acd361e465af559a70c41f5e.json
4bbc3a956b792f8a8e5259be0ef71a592ca75585.json
…
```

Le second passage est instantané et ne fait aucune requête. Un cache a pourtant son prix : il ne voit pas les changements. Si Open Library corrige demain la fiche de *Fondation*, l'outil continuera de servir l'ancienne réponse tant que son fichier existe. Pour une liste préparée une fois, c'est acceptable, et `rm -rf cache` repart de zéro ; un outil qui tourne longtemps donnerait une durée de vie à chaque fichier, en comparant sa date de modification à l'heure actuelle.
