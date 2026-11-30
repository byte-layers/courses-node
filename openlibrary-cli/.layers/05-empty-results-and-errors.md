---
title: "05 - Les livres introuvables, les erreurs, puis le vrai service"
description: "Signaler sur stderr les livres introuvables, rattraper l'erreur d'un livre sans arrêter les autres, faire un bilan et rendre le code 1 s'il y a eu des erreurs ; puis lancer l'outil sur le vrai Open Library, deux fois, et lire ce qui s'est passé."
---

Contre la copie locale, tout répond vite et bien. Le vrai service est plus rude : des livres qu'il ne connaît pas, des réponses lentes, parfois une erreur. Un outil qui s'arrête au premier problème perd tout le travail déjà fait. Cette étape ne donne plus de squelette : vous savez rattraper une erreur et choisir un code de sortie.

## 05.1 - Un livre en erreur n'arrête pas les autres

<!-- goal: implement -->

Deux cas sont à distinguer, parce qu'ils ne veulent pas dire la même chose :

| Cas | Ce qu'il veut dire | Ce que fait l'outil |
|---|---|---|
| **introuvable** : la réponse est bonne, `docs` est vide | Open Library ne connaît pas ce livre ; redemander ne changera rien | le résultat `found: false` reste dans le JSON, une ligne `  introuvable : « … »` sur stderr |
| **erreur** : `search` lève une erreur (code de statut 503, délai dépassé, pas de réseau) | le service n'a pas répondu ; réessayer plus tard peut marcher | rien dans le JSON ni dans le cache, une ligne `  erreur : « … » (cause)` sur stderr, et on passe au livre suivant |

Quand `fetch` échoue faute de réseau, son erreur dit seulement `fetch failed` ; la vraie raison est dans **`error.cause`**, dont la propriété `code` vaut par exemple `ECONNREFUSED` (personne n'écoute à cette adresse) ou `ENOTFOUND` (le nom de domaine ne se résout pas). Le bilan attendu, en dernière ligne de stderr :

```text
8 livres : 6 trouvés, 2 introuvable(s), 0 erreur(s) ; 7 requête(s), 1 depuis le cache
```

Et le code de sortie : **0** sans erreur, même avec des livres introuvables, puisque le JSON est complet ; **1** s'il y a eu au moins une erreur, puisqu'il manque des livres et qu'une nouvelle exécution peut les récupérer.

🚧 **À écrire** : dans `enrich.mjs`, un `try … catch` autour de chaque `lookup`, les deux lignes du tableau sur stderr, des compteurs `found`, `missing` et `errors` dans `stats`, le bilan, puis **`process.exit`** avec le bon code.

📖 [`Error.prototype.cause` (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Error/cause) · [`continue` (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Statements/continue) · [Les erreurs système de Node et leur `code`](https://nodejs.org/api/errors.html#common-system-errors)

```hint
Dans le `catch` : `console.error(`  erreur : « ${title} » (${error.cause?.code ?? error.message})`)`, puis `continue` pour passer au livre suivant sans ajouter de résultat. Une erreur levée par `search` arrive avant l'écriture du fichier de cache : elle n'est pas gardée, et la prochaine exécution redemandera ce livre.
```

Le contrôle lance votre outil contre la copie locale sur la liste, puis sur une petite liste dont le deuxième livre, `Erreur 503`, fait répondre une erreur par la copie.

```verify
cd ~/byte-layers/node/openlibrary-enrich 2>/dev/null && [ -f tools/fake-openlibrary.mjs ] && [ -f books.csv ] || { echo "Les fichiers de l'étape 01 manquent dans ~/byte-layers/node/openlibrary-enrich : jouez l'étape 01."; exit 1; }
[ -f enrich.mjs ] || { echo "Il n'y a pas de enrich.mjs : commencez par l'étape 02."; exit 1; }
rm -rf cache; rm -f /tmp/ol-journal.txt
node tools/fake-openlibrary.mjs 3025 /tmp/ol-journal.txt 2>/dev/null & server=$!
trap 'kill $server 2>/dev/null; rm -rf ~/byte-layers/node/openlibrary-enrich/cache' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null http://127.0.0.1:3025/ && break; sleep 0.3; done
kill -0 $server 2>/dev/null || { echo "La copie locale de l'API n'a pas démarré : le port 3025 est peut-être pris par un autre programme."; exit 1; }
export OPENLIBRARY_URL=http://127.0.0.1:3025
node enrich.mjs books.csv > /tmp/ol-out.json 2>/tmp/ol-err.txt; code=$?
[ $code -eq 0 ] || { echo "Sur books.csv, deux livres sont introuvables mais aucun en erreur : attendu le code 0, trouvé $code."; exit 1; }
grep -q "introuvable : « Le Nom du vent »" /tmp/ol-err.txt || { echo "Le Nom du vent doit être signalé sur stderr : « introuvable : « Le Nom du vent » »."; exit 1; }
tail -1 /tmp/ol-err.txt | grep -q "6 trouvés, 2 introuvable(s), 0 erreur(s)" || { echo "Bilan attendu en dernière ligne de stderr : « 8 livres : 6 trouvés, 2 introuvable(s), 0 erreur(s) ; … » ; trouvé : $(tail -1 /tmp/ol-err.txt)"; exit 1; }
printf 'title,author\nDune,Frank Herbert\nErreur 503,Personne\nHypérion,Dan Simmons\n' > /tmp/ol-errors.csv
node enrich.mjs /tmp/ol-errors.csv > /tmp/ol-out2.json 2>/tmp/ol-err2.txt; code=$?
[ $code -eq 1 ] || { echo "Avec un livre en erreur : attendu le code 1, trouvé $code."; exit 1; }
grep -q "erreur : « Erreur 503 »" /tmp/ol-err2.txt || { echo "Le livre en erreur doit être signalé sur stderr : « erreur : « Erreur 503 » (…) »."; exit 1; }
node -e '
let r; try { r = JSON.parse(require("fs").readFileSync("/tmp/ol-out2.json", "utf8")); } catch { console.log("Avec un livre en erreur, la sortie standard doit rester le JSON des autres livres."); process.exit(1); }
if (r.length !== 2 || r[1].title !== "Hypérion") { console.log("Avec un livre en erreur : attendu les 2 autres livres dans le JSON, Dune puis Hypérion ; trouvé " + JSON.stringify(r.map((x) => x.title))); process.exit(1); }
' || exit 1
echo "Un livre introuvable est signalé, un livre en erreur n'arrête pas les autres, et le code dit s'il en manque."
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
EOF
```
````

## 05.2 - Le vrai Open Library, deux fois

<!-- goal: run, observe -->

L'outil est prêt pour le vrai service. Le bloc suivant vide le cache, puis lance l'outil deux fois sur `openlibrary.org`, sans `OPENLIBRARY_URL` : huit requêtes au plus, à une seconde d'écart, puis seulement celles qui ont échoué. Il demande le réseau ; sans réseau, chaque livre finit en erreur (`ENOTFOUND`, le nom openlibrary.org ne se résout pas) et le code de sortie est 1, ce qui est le comportement attendu.

```exec
cd ~/byte-layers/node/openlibrary-enrich && rm -rf cache && node enrich.mjs books.csv > real.json; echo "code de sortie : $?"; node enrich.mjs books.csv > real.json; echo "code de sortie : $?"
```

Le 30 novembre 2026, ce lancement a donné ceci ; le premier passage a pris 26 secondes, le second 4 :

```text
  erreur : « Dune » (ECONNRESET)
  erreur : « L'Étranger » (UND_ERR_CONNECT_TIMEOUT)
  introuvable : « Le Nom du vent »
  introuvable : « Chroniques du jardin imaginaire »
8 livres : 4 trouvés, 2 introuvable(s), 2 erreur(s) ; 8 requête(s), 0 depuis le cache
code de sortie : 1
  introuvable : « Le Nom du vent »
  introuvable : « Chroniques du jardin imaginaire »
8 livres : 6 trouvés, 2 introuvable(s), 0 erreur(s) ; 1 requête(s), 7 depuis le cache
code de sortie : 0
```

Tout ce que le lab a préparé s'y voit. Deux requêtes ont échoué, le genre d'incident qu'un vrai service réserve : la connexion coupée par le serveur (`ECONNRESET`), puis une connexion qui n'a pas pu s'établir à temps (`UND_ERR_CONNECT_TIMEOUT`). L'outil les a signalées, a continué, et a rendu le code 1. Comme une erreur n'est pas gardée en cache, le second *Dune*, en fin de liste, a refait la requête et l'a obtenue : 8 requêtes et non 7. Au second passage, seul *L'Étranger* manquait : une requête, sept réponses du cache, et le code 0. Vos chiffres seront sans doute différents, selon l'humeur du service ; les deux livres introuvables, eux, sont ceux que la copie locale annonçait : un livre absent du catalogue, et un livre que le catalogue ne connaît pas sous son titre français.

Ouvrez `real.json` : *Fondation* y est associé à *Prélude à Fondation*. Le champ `matchedTitle` est là pour ça ; avant d'importer, un humain relit les lignes où il diffère du titre de la liste.

> ⚖️ **Limite.** Cet outil fait une requête par livre. Pour huit, ou quelques dizaines, c'est l'usage prévu. Les règles d'Open Library citent parmi les choses à ne pas faire des centaines de requêtes d'un livre chacune : pour tout un catalogue, on télécharge les [exports mensuels](https://openlibrary.org/developers/dumps), et on cherche dedans, sans plus rien demander au service.

## Récap

- Avant d'appeler un service public, on lit ses **règles** : s'identifier, respecter un **débit**, mettre en **cache**, ne pas s'en servir en masse.
- **`fetch`** envoie la requête ; **`URLSearchParams`** encode les paramètres, l'en-tête **`User-Agent`** donne le nom de l'outil et un e-mail, **`AbortSignal.timeout`** fixe un délai maximal, et `response.ok` dit si le code de statut est bon.
- Une boucle **`for … of`** avec `await` fait **une requête à la fois** ; une **pause** avec `setTimeout` de `node:timers/promises` respecte la limite de débit.
- Un **cache sur le disque**, un fichier par recherche nommé par une **empreinte**, évite de redemander, y compris d'une exécution à l'autre ; il ne voit pas les changements du service.
- Un résultat **vide** n'est pas une **erreur** : le premier se signale et se garde, la seconde se rattrape avec `try … catch`, ne bloque pas les autres livres et donne le **code de sortie** 1.

Pour faire travailler ensemble un dossier surveillé, cette API et l'écriture des résultats, en modules qui ne se connaissent pas : le challenge [Un dossier d'arrivée qui enrichit les livres tout seul](https://byte-layers.com/fr/challenges/book-inbox-watcher).

## Nettoyage

Ce bloc supprime le dossier du lab, le cache compris, et les fichiers que les contrôles ont écrits dans `/tmp`.

```exec
rm -rf ~/byte-layers/node/openlibrary-enrich /tmp/ol-*.json /tmp/ol-*.txt /tmp/ol-errors.csv
```
