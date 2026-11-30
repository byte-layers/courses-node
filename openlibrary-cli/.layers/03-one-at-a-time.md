---
title: "03 - Toute la liste, une requête à la fois"
description: "Lire la liste de livres, chercher chaque livre l'un après l'autre avec une pause d'une seconde entre deux requêtes, garder pour chacun ce que veut l'application (trouvé ou non, titre trouvé, identifiant, année, ISBN) et écrire le tableau en JSON."
---

`search` cherche un livre. L'outil doit en chercher huit, et la façon de les enchaîner compte : huit requêtes lancées d'un coup font exactement ce qu'Open Library demande d'éviter.

## 03.1 - Enchaîner les recherches, avec une pause

<!-- goal: implement, connect -->

Une boucle **`for … of`** qui fait `await search(…)` attend chaque réponse avant de passer au livre suivant : une seule requête est en cours à la fois. Entre deux requêtes, une **pause** d'une seconde respecte la limite d'Open Library, une requête par seconde sans marge de discussion. Node fournit une pause qui s'attend avec `await` : la fonction **`setTimeout`** du module `node:timers/promises`.

> 💡 **Remarque.** `Promise.all(books.map((b) => search(b.title, b.author)))` lancerait les huit requêtes en même temps. C'est plus rapide, et c'est une rafale : pour un service public, on ne le fait pas.

Ce que l'outil garde de chaque résultat, pour l'application de catalogue :

| Clé | Valeur | Si le livre est introuvable |
|---|---|---|
| `title`, `author` | ceux de la liste | ceux de la liste |
| `found` | `true` | `false`, et rien d'autre |
| `matchedTitle` | le titre trouvé, `doc.title` | - |
| `workKey` | l'identifiant de l'œuvre, `doc.key` | - |
| `firstPublishYear` | `doc.first_publish_year`, ou `null` s'il manque | - |
| `isbn` | le premier ISBN, `doc.isbn[0]`, ou `null` | - |

🚧 **À écrire** : dans `enrich.mjs`, remplacez les trois dernières lignes de l'étape 02. L'outil se lance maintenant avec `node enrich.mjs books.csv` : sans argument, un message d'usage sur stderr et le code 1. Lisez le fichier, sautez la ligne d'en-tête et les lignes vides, et coupez chaque ligne à la virgule en `{ title, author }`. Écrivez une fonction `toResult(title, author, doc)` qui rend l'objet du tableau. Puis, dans une boucle `for … of`, cherchez chaque livre, avec une pause de 1 000 ms avant chaque requête sauf la première, et écrivez le tableau des résultats sur stdout, en JSON indenté.

📖 [`setTimeout` de `node:timers/promises`](https://nodejs.org/api/timers.html#timerspromisessettimeoutdelay-value-options) · [`for...of` (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Statements/for...of) · [`Array.prototype.entries` (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Array/entries) · [Le chaînage optionnel `?.` (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Operators/Optional_chaining)

```hint
`import { setTimeout as sleep } from "node:timers/promises";` renomme la fonction, pour ne pas la confondre avec le `setTimeout` habituel ; `await sleep(1000)` attend une seconde. `for (const [i, { title, author }] of books.entries())` donne le rang `i` de chaque livre : la pause se fait `if (i > 0)`. Pour l'ISBN : `doc.isbn?.[0] ?? null`.
```

Le contrôle lance votre outil sur `books.csv` contre la copie locale, environ 8 secondes à cause des pauses, puis lit le JSON et le journal des requêtes : leur nombre, et l'écart entre la fin de l'une et le début de la suivante.

```verify
cd ~/byte-layers/node/openlibrary-enrich 2>/dev/null && [ -f tools/fake-openlibrary.mjs ] && [ -f books.csv ] || { echo "Les fichiers de l'étape 01 manquent dans ~/byte-layers/node/openlibrary-enrich : jouez l'étape 01."; exit 1; }
[ -f enrich.mjs ] || { echo "Il n'y a pas de enrich.mjs : commencez par l'étape 02."; exit 1; }
rm -f /tmp/ol-journal.txt
node tools/fake-openlibrary.mjs 3025 /tmp/ol-journal.txt 2>/dev/null & server=$!
trap 'kill $server 2>/dev/null' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null http://127.0.0.1:3025/ && break; sleep 0.3; done
kill -0 $server 2>/dev/null || { echo "La copie locale de l'API n'a pas démarré : le port 3025 est peut-être pris par un autre programme."; exit 1; }
export OPENLIBRARY_URL=http://127.0.0.1:3025
node enrich.mjs >/dev/null 2>&1 && { echo "Sans argument, l'outil doit sortir avec le code 1 et un message d'usage."; exit 1; }
node enrich.mjs books.csv > /tmp/ol-out.json 2>/tmp/ol-err.txt || { echo "L'outil sort en erreur sur books.csv :"; head -5 /tmp/ol-err.txt; exit 1; }
node -e '
const fs = require("fs");
const fail = (m) => { console.log(m); process.exit(1); };
let results; try { results = JSON.parse(fs.readFileSync("/tmp/ol-out.json", "utf8")); } catch { fail("La sortie standard doit être le tableau des résultats, en JSON."); }
if (!Array.isArray(results) || results.length !== 8) fail(`Attendu un tableau de 8 résultats, un par ligne de books.csv, trouvé ${Array.isArray(results) ? results.length : typeof results}.`);
const dune = results[0];
if (dune.found !== true || dune.workKey !== "/works/OL893414W" || dune.firstPublishYear !== 1965 || dune.isbn !== "2266320548") fail("Dune : attendu found true, workKey /works/OL893414W, firstPublishYear 1965, isbn 2266320548 ; trouvé " + JSON.stringify(dune));
const hyperion = results.find((r) => r.title === "Hypérion");
if (hyperion?.matchedTitle !== "Hyperion") fail("Hypérion : matchedTitle doit garder le titre trouvé (doc.title) ; trouvé " + JSON.stringify(hyperion));
const missing = results.find((r) => r.title === "Le Nom du vent");
if (missing?.found !== false) fail("Le Nom du vent est introuvable : attendu found false ; trouvé " + JSON.stringify(missing));
const reqs = fs.readFileSync("/tmp/ol-journal.txt", "utf8").trim().split("\n").map(JSON.parse).filter((l) => l.title);
if (reqs.length !== 8) fail(`La copie locale a reçu ${reqs.length} recherches, attendu 8.`);
for (let i = 1; i < reqs.length; i++) {
  if (reqs[i].start < reqs[i - 1].end) fail(`Deux requêtes en même temps (« ${reqs[i - 1].title} » et « ${reqs[i].title} ») : attendez chaque réponse avec await dans une boucle for … of.`);
  if (reqs[i].start - reqs[i - 1].end < 900) fail(`Seulement ${reqs[i].start - reqs[i - 1].end} ms entre « ${reqs[i - 1].title} » et « ${reqs[i].title} » : une pause de 1 000 ms est attendue entre deux requêtes.`);
}
' || exit 1
echo "8 recherches, une à la fois, à plus d'une seconde d'écart."
```

````solution
`enrich.mjs` :

```javascript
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
```

Pour écrire ce fichier d'un coup depuis le terminal, ce bloc le remplace par la solution :

```bash
cat > ~/byte-layers/node/openlibrary-enrich/enrich.mjs <<'EOF'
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
EOF
```
````

## 03.2 - Lancer la liste et relire ce qu'elle a trouvé

<!-- goal: run, observe -->

Lancez l'outil sur la liste, contre la copie locale, avec `time` devant pour mesurer sa durée ; le résultat va dans `out.json`.

```exec
cd ~/byte-layers/node/openlibrary-enrich && time bash tools/with-fake.sh node enrich.mjs books.csv > out.json
```

L'outil met un peu moins de 9 secondes : sept pauses d'une seconde, huit réponses de la copie locale, qui en met 0,15 chacune, et son démarrage.

```text
real	0m8.769s
```

La lenteur est voulue : c'est le prix d'un client poli, et pour huit livres il est faible. Le bloc suivant affiche, pour chaque livre, le titre de la liste et le titre trouvé.

```exec
cd ~/byte-layers/node/openlibrary-enrich && grep -E '"(title|matchedTitle)"' out.json
```

Les deux titres de chaque livre se suivent ; un livre introuvable n'a pas de `matchedTitle`.

🚧 **À écrire** : relisez cette sortie. Plusieurs titres trouvés s'écrivent autrement que ceux de la liste, mais un seul désigne une autre œuvre. Écrivez le titre de liste de ce livre, seul sur une ligne, dans `~/byte-layers/node/openlibrary-enrich/review.txt` : c'est la liste des livres à faire vérifier par un humain avant l'import.

📖 [Open Library : les champs `title` et `key` d'un résultat de recherche](https://openlibrary.org/dev/docs/api/search)

```hint
Une majuscule ou un accent de différence, `Les fourmis` ou `Hyperion`, désigne la même œuvre. Cherchez un titre trouvé qui ajoute des mots, et une année de première publication qui ne colle pas avec le livre.
```

Le contrôle lit `review.txt`.

```verify
cd ~/byte-layers/node/openlibrary-enrich 2>/dev/null && [ -f review.txt ] || { echo "Il n'y a pas de review.txt dans ~/byte-layers/node/openlibrary-enrich."; exit 1; }
grep -qx "Fondation" review.txt || { echo "review.txt doit contenir, seul sur une ligne, le titre de liste du livre associé à une autre œuvre."; exit 1; }
[ "$(grep -c . review.txt)" -eq 1 ] || { echo "review.txt contient plusieurs livres : une majuscule ou un accent de différence ne change pas l'œuvre."; exit 1; }
echo "Le livre associé à une autre œuvre est repéré : il ira dans la liste à relire avant l'import."
```

````solution
Le livre est *Fondation*, associé à *Prélude à Fondation*, de 1989 :

```bash
cd ~/byte-layers/node/openlibrary-enrich && echo "Fondation" > review.txt
```
````

Deux choses doivent encore vous gêner. *Dune* est cherché deux fois, première et dernière ligne de `books.csv` : la même requête, la même réponse, une seconde de plus. Et relancer l'outil refait les huit requêtes, alors que rien n'a changé chez Open Library. C'est l'objet de l'étape suivante.
