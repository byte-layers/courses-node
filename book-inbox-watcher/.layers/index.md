---
title: "Un dossier d'arrivée qui enrichit les livres tout seul"
description: "Challenge : construire avec Node seul un programme qui surveille un dossier. Quand une liste de livres en CSV y arrive, un module la lit et émet un événement, un deuxième interroge l'API d'Open Library et en émet un autre, un troisième écrit le JSON enrichi. Trois modules qui ne se connaissent pas, une requête à la fois même quand deux fichiers arrivent ensemble, et un fichier refusé qui n'arrête rien."
tags:
  - challenge
  - nodejs
  - events
  - fs
  - api
difficulty: beginner
duration: 120
introTitle: "Le défi"
requires: "0.13.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Construire un programme qui surveille un dossier et enchaîne lecture, enrichissement et écriture par événements, en modules découplés."
  goal_verbs: [implement, connect, run]
  level: beginner
  profile: [learner]
  knows: ["les événements de Node : EventEmitter, on, emit, l'événement error", "fs.watch et ses événements en double", "fetch, un en-tête User-Agent, une pause entre deux requêtes", "lire et écrire un fichier avec node:fs", "les modules ES : import et export"]
  subject: ["programme qui tourne en continu", "modules découplés par un bus d'événements", "surveiller un dossier", "une file d'attente commune pour plusieurs sources", "une erreur qui n'arrête pas le programme"]
  proof: verify
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Une association de lecteurs reçoit des listes de livres de partout : un export du tableur d'une bibliothèque, une liste envoyée par un membre, une commande de libraire. Pour chacune, il faut retrouver l'identifiant de chaque livre chez **Open Library**, son année de première publication et un ISBN, puis produire un fichier JSON qu'une application de catalogue importera. Aujourd'hui, quelqu'un lance un script à la main à chaque liste reçue.

Vous construisez le programme qui le fait tout seul : il **tourne en continu** et surveille un dossier `inbox/`. Quand un CSV y arrive, il le lit, interroge Open Library pour chaque livre, et écrit le résultat dans `out/`. Le défi est dans l'organisation : **trois modules qui ne se connaissent pas**, reliés seulement par des **événements** sur un bus. Le lecteur ne sait pas qu'un enrichisseur existe, l'enrichisseur ne sait pas où vont ses résultats. Demain, on ajoutera un module qui envoie un résumé par e-mail, sans toucher aux trois autres.

Chaque tâche donne un objectif et des critères ; un bouton lance le contrôle correspondant, qui démarre votre programme avec une copie locale d'Open Library, dépose des fichiers dans un dossier temporaire, puis regarde ce qui en sort. Toute écriture qui produit le bon résultat est acceptée. Essayez d'abord sans indice : ils se dévoilent un par un, du plus général au plus précis, et la **solution** reste en dernier recours.

## Avant de commencer

- **Ce qu'il faut savoir** : écouter et émettre des événements avec `EventEmitter`, surveiller un dossier avec `fs.watch`, interroger une API avec `fetch`. Si l'un de ces gestes est nouveau, voyez [Les événements de Node](https://byte-layers.com/fr/bits/node-events), [Surveiller un dossier et lire un gros fichier](https://byte-layers.com/fr/bits/fs-watch-streams) et le lab [Enrichir une liste de livres avec l'API d'Open Library](https://byte-layers.com/fr/labs/openlibrary-cli).
- **Ce qu'il faut avoir** : **Node.js 24 (LTS)**, `curl`, et les ports 3026, 3027 et 3028 libres pour les contrôles. Aucun paquet npm n'est nécessaire.
- **Votre dossier de travail** : `~/byte-layers/node/inbox-watcher`. Les contrôles n'inspectent que ce dossier, et n'y écrivent rien : ils donnent à votre programme un dossier d'arrivée et un dossier de sortie temporaires.
- **L'ordre compte** : chaque tâche enrichit le programme de la précédente. Faites-les dans l'ordre.

## Le cahier des charges

Le programme tient en **quatre fichiers**, dans `~/byte-layers/node/inbox-watcher` :

| Fichier | Rôle |
|---|---|
| `main.mjs` | crée le bus, un `EventEmitter`, et y branche les trois modules ; c'est le seul fichier qui les importe |
| `reader.mjs` | surveille le dossier d'arrivée ; pour chaque CSV arrivé, lit les livres et émet **`parsed`** |
| `enricher.mjs` | écoute `parsed`, interroge Open Library pour chaque livre, émet **`enriched`** |
| `writer.mjs` | écoute `enriched`, écrit le JSON dans le dossier de sortie |

Et l'interface que les contrôles utilisent :

| Élément | Ce qui est attendu |
|---|---|
| lancement | `node main.mjs <inbox> <out>`, depuis le dossier de travail ; le programme crée les deux dossiers s'ils manquent et tourne jusqu'à Ctrl+C |
| CSV d'arrivée | une ligne d'en-tête avec les colonnes `title` et `author`, séparées par des virgules, puis un livre par ligne |
| fichier traité | déplacé dans `<inbox>/done/`, pour ne jamais être traité deux fois |
| sortie | `<out>/<nom du CSV sans .csv>.json` : un tableau, un objet par livre (voir le tableau des champs ci-dessous) |
| API | `search.json` à l'adresse donnée par la variable d'environnement **`OPENLIBRARY_URL`**, `https://openlibrary.org` par défaut |
| politesse | un en-tête `User-Agent` avec le nom du programme et une adresse e-mail ; **une seule requête à la fois**, même quand plusieurs fichiers arrivent ensemble, avec une pause d'une seconde entre deux requêtes |
| erreurs | un message sur la sortie d'erreur, et le programme continue |

Les deux événements transportent toujours la même forme, pour qu'un module puisse être essayé seul :

| Événement | Émis par | Données |
|---|---|---|
| `parsed` | `reader.mjs` | `{ file, books }` : `file` est le nom du CSV (`emprunts-centre.csv`), `books` un tableau de `{ title, author }` |
| `enriched` | `enricher.mjs` | `{ file, books }` : le même `file`, et un résultat par livre (tableau suivant) |

Un résultat, celui qu'écrit `writer.mjs`, se construit à partir du premier élément de `docs` dans la réponse de `search.json` (paramètres `title`, `author`, `fields=key,title,author_name,first_publish_year,isbn`, `limit=1`) :

| Champ | Valeur | Si `docs` est vide |
|---|---|---|
| `title`, `author` | ceux du CSV | ceux du CSV |
| `found` | `true` | `false`, et aucun autre champ |
| `matchedTitle` | `doc.title`, le titre trouvé | - |
| `workKey` | `doc.key`, l'identifiant de l'œuvre | - |
| `firstPublishYear` | `doc.first_publish_year`, ou `null` | - |
| `isbn` | le premier de `doc.isbn`, ou `null` | - |

Le trajet d'un fichier, de son arrivée à son JSON, passe par le bus. Le schéma ne montre que les noms qui circulent ; ce que chaque module fait de l'événement reçu est à vous.

```mermaid
flowchart LR
  inbox[["inbox/emprunts-centre.csv"]] --> reader
  reader -- "parsed" --> bus((bus))
  bus -- "parsed" --> enricher
  enricher -- "enriched" --> bus
  bus -- "enriched" --> writer
  writer --> out[["out/emprunts-centre.json"]]
```

Voici le programme attendu à l'œuvre, lancé contre la copie locale d'Open Library : un CSV de trois livres déposé dans `inbox/`, puis un export de tableur aux mauvaises colonnes. Sa sortie d'erreur :

```text
Surveille inbox/, écrit dans out/ (Ctrl+C pour arrêter)
lu : emprunts-centre.csv (3 livres)
écrit : out/emprunts-centre.json
erreur : export-tableur.csv : il faut les colonnes title et author
```

Et le début de `out/emprunts-centre.json` :

```json
[
  {
    "title": "Dune",
    "author": "Frank Herbert",
    "found": true,
    "matchedTitle": "Dune",
    "workKey": "/works/OL893414W",
    "firstPublishYear": 1965,
    "isbn": "2266320548"
  },
  {
    "title": "Le Nom du vent",
    "author": "Patrick Rothfuss",
    "found": false
  }
]
```

# Tâche 1 : trois modules reliés par un bus

## Ce qu'il faut faire

<!-- goal: implement, connect -->

Créez les quatre fichiers et branchez-les. Le lecteur surveille le dossier et émet `parsed` avec les livres lus, l'écrivain écrit le JSON qu'il reçoit avec `enriched`. L'enrichisseur peut rester minimal à cette étape : il répond à `parsed` par `enriched`, avec `found: false` pour chaque livre, sans encore appeler l'API.

**Critères :**

- `reader.mjs`, `enricher.mjs` et `writer.mjs` exportent chacun une fonction qui reçoit le bus, et aucun n'importe un autre module ;
- `main.mjs` importe les trois, crée le bus avec `EventEmitter`, et les branche ;
- chaque module fonctionne **seul** : le contrôle l'importe sans les autres, le branche sur un `EventEmitter` neuf, puis lui donne de quoi travailler. `reader.mjs` doit émettre `parsed` quand un CSV arrive dans le dossier surveillé, `enricher.mjs` répondre à `parsed` par `enriched` pour le même fichier, `writer.mjs` écrire le JSON quand il reçoit `enriched` ;
- les données des événements ont la forme du cahier des charges.

```hint
Une forme qui marche : `export function startReader(bus, inbox) { … }`, `export function startEnricher(bus) { … }`, `export function startWriter(bus, out) { … }`. Dans `main.mjs`, `const bus = new EventEmitter();`, puis un appel à chacune.
```

```hint
L'ordre des branchements compte : un événement émis sans écouteur est perdu. Branchez l'écrivain et l'enrichisseur avant de démarrer le lecteur, et inscrivez sur le bus un écouteur `error` dès sa création.
```

```hint
Le lecteur combine trois gestes : être prévenu par `fs.watch`, ignorer les annonces en double d'un même fichier, puis lire le CSV et le ranger dans `done/` avant d'émettre. Le bit sur `fs.watch` montre la minuterie par nom de fichier.
```

```verify
# 01-modules.sh : Trois modules qui ne se connaissent pas (poids : 2)
D=~/byte-layers/node/inbox-watcher
command -v node >/dev/null 2>&1 || { echo "Node.js est introuvable : installez Node.js 24."; exit 1; }
for f in main.mjs reader.mjs enricher.mjs writer.mjs; do
  [ -f "$D/$f" ] || { echo "Attendu : $D/$f. Trouvé : rien. À regarder : les quatre fichiers du rendu attendu."; exit 1; }
done
for f in reader enricher writer; do
  for other in reader enricher writer; do
    [ "$f" = "$other" ] && continue
    if grep -Eq "from ['\"]\./$other(\.mjs)?['\"]|import\(['\"]\./$other" "$D/$f.mjs"; then
      echo "Attendu : $f.mjs ne connaît aucun autre module. Trouvé : il importe ./$other.mjs. À regarder : passez par les événements du bus."
      exit 1
    fi
  done
done
for f in reader enricher writer; do
  grep -Eq "from ['\"]\./$f(\.mjs)?['\"]" "$D/main.mjs" || { echo "Attendu : main.mjs importe ./$f.mjs. Trouvé : pas d'import. À regarder : c'est main.mjs qui branche les modules."; exit 1; }
done
T=$(mktemp -d)
trap 'kill $FAKE 2>/dev/null; wait $FAKE 2>/dev/null; rm -rf "$T"' EXIT
cat > "$T/fake.mjs" <<'EOF'
// Faux Open Library : réponses enregistrées le 2026-11-30, journal des requêtes
import { createServer } from "node:http";
import { appendFileSync } from "node:fs";
const DOCS = {
  "dune": { key: "/works/OL893414W", title: "Dune", author_name: ["Frank Herbert"], first_publish_year: 1965, isbn: ["2266320548"] },
  "hypérion": { key: "/works/OL1963268W", title: "Hyperion", author_name: ["Dan Simmons"], first_publish_year: 1989, isbn: ["8374805579"] },
  "les fourmis": { key: "/works/OL136531W", title: "Les fourmis", author_name: ["Bernard Werber"], first_publish_year: 1991, isbn: ["2226052577"] },
  "fondation": { key: "/works/OL32890850W", title: "Prélude à Fondation", author_name: ["Isaac Asimov"], first_publish_year: 1989, isbn: ["9782266256988"] },
};
createServer((req, res) => {
  const url = new URL(req.url, "http://localhost");
  const title = url.searchParams.get("title") ?? "";
  const start = Date.now();
  setTimeout(() => {
    appendFileSync(process.argv[3], JSON.stringify({ start, end: Date.now(), ua: req.headers["user-agent"] ?? "", title }) + "\n");
    const doc = url.pathname === "/search.json" ? DOCS[title.toLowerCase()] : undefined;
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ numFound: doc ? 1 : 0, start: 0, docs: doc ? [doc] : [] }));
  }, 150);
}).listen(Number(process.argv[2]), "127.0.0.1");
EOF
node "$T/fake.mjs" 3029 "$T/requests.log" & FAKE=$!
for _ in $(seq 1 30); do curl -s -o /dev/null "http://127.0.0.1:3029/" && break; sleep 0.2; done
# Chaque module est importé seul, branché sur un bus neuf, puis mis à l'épreuve par un événement ou un fichier
cat > "$T/probe.mjs" <<'EOF'
import { EventEmitter } from "node:events";
import { pathToFileURL } from "node:url";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
const [file, kind, dir] = process.argv.slice(2);
const fail = (m) => { console.log(m); process.exit(1); };
let mod;
try { mod = await import(pathToFileURL(file).href); } catch (e) { fail(`Attendu : ${kind}.mjs qui se charge seul. Trouvé : ${e.message}`); }
const start = Object.values(mod).find((v) => typeof v === "function");
if (!start) fail(`Attendu : ${kind}.mjs exporte une fonction qui reçoit le bus. Trouvé : aucune fonction exportée.`);
const bus = new EventEmitter();
bus.on("error", (e) => console.error(`erreur : ${e.message}`));
const WAIT = {
  enricher: "Attendu : enricher.mjs, seul sur un bus neuf, répond à « parsed » par « enriched ». Trouvé : rien en 10 s.",
  writer: "Attendu : writer.mjs, seul sur un bus neuf, écrit essai.json dans le dossier de sortie quand il reçoit « enriched ». Trouvé : rien en 10 s.",
  reader: "Attendu : reader.mjs, seul sur un bus neuf, émet « parsed » quand un CSV arrive dans le dossier surveillé. Trouvé : rien en 10 s.",
};
setTimeout(() => fail(WAIT[kind]), 10000);
if (kind === "enricher") {
  bus.on("enriched", (p) => {
    if (p?.file !== "essai.csv" || !Array.isArray(p.books) || p.books.length !== 1 || p.books[0]?.title !== "Dune")
      fail("Attendu : « enriched » avec { file: \"essai.csv\", books: [un résultat pour Dune] }. Trouvé : " + JSON.stringify(p));
    process.exit(0);
  });
  start(bus, dir);
  bus.emit("parsed", { file: "essai.csv", books: [{ title: "Dune", author: "Frank Herbert" }] });
}
if (kind === "writer") {
  start(bus, dir);
  const books = [{ title: "Dune", author: "Frank Herbert", found: false }];
  bus.emit("enriched", { file: "essai.csv", books });
  const target = join(dir, "essai.json");
  setInterval(() => {
    if (!existsSync(target)) return;
    let data;
    try { data = JSON.parse(readFileSync(target, "utf8")); } catch { return; }
    if (JSON.stringify(data) !== JSON.stringify(books)) fail("Attendu : essai.json contient le tableau books reçu. Trouvé : " + JSON.stringify(data));
    process.exit(0);
  }, 100);
}
if (kind === "reader") {
  bus.on("parsed", (p) => {
    const b = p?.books;
    if (p?.file !== "essai.csv" || !Array.isArray(b) || b.length !== 2 || b[1]?.title !== "Hypérion" || b[1]?.author !== "Dan Simmons")
      fail("Attendu : « parsed » avec { file: \"essai.csv\", books: [{ title, author }, …] }, deux livres. Trouvé : " + JSON.stringify(p));
    process.exit(0);
  });
  start(bus, dir);
  setTimeout(() => writeFileSync(join(dir, "essai.csv"), "title,author\nDune,Frank Herbert\nHypérion,Dan Simmons\n"), 500);
}
EOF
for f in enricher writer reader; do
  mkdir -p "$T/$f"
  (cd "$D" && OPENLIBRARY_URL=http://127.0.0.1:3029 node "$T/probe.mjs" "$D/$f.mjs" "$f" "$T/$f") 2> "$T/$f.err" || { tail -3 "$T/$f.err"; exit 1; }
done
echo "Objectif 1 (2 points) : chaque module, importé seul sur un bus neuf, fait son travail ; seul main.mjs les connaît."
```

````solution
Les quatre fichiers de cette étape, puis le bloc qui les écrit d'un coup depuis le terminal.

`main.mjs` :

```javascript
// main.mjs : branche les trois modules sur un même bus d'événements
import { EventEmitter } from "node:events";
import { mkdirSync } from "node:fs";
import { startReader } from "./reader.mjs";
import { startEnricher } from "./enricher.mjs";
import { startWriter } from "./writer.mjs";

const [inbox = "inbox", out = "out"] = process.argv.slice(2);
mkdirSync(inbox, { recursive: true });
mkdirSync(out, { recursive: true });

const bus = new EventEmitter();
bus.on("error", (error) => console.error(`erreur : ${error.message}`));
bus.on("parsed", ({ file, books }) => console.error(`lu : ${file} (${books.length} livres)`));
bus.on("written", ({ path }) => console.error(`écrit : ${path}`));

startWriter(bus, out);
startEnricher(bus);
startReader(bus, inbox);
console.error(`Surveille ${inbox}/, écrit dans ${out}/ (Ctrl+C pour arrêter)`);
```

`reader.mjs` :

```javascript
// reader.mjs : surveille le dossier d'arrivée, lit chaque CSV, émet « parsed »
import { watch, readFileSync, existsSync, mkdirSync, renameSync } from "node:fs";
import { join } from "node:path";

function parseBooks(text, file) {
  const lines = text.replace(/^﻿/, "").split(/\r?\n/).filter((line) => line.trim() !== "");
  const header = (lines[0] ?? "").split(",").map((name) => name.trim().toLowerCase());
  const titleAt = header.indexOf("title");
  const authorAt = header.indexOf("author");
  return lines.slice(1).map((line) => {
    const fields = line.split(",").map((field) => field.trim());
    return { title: fields[titleAt], author: fields[authorAt] };
  });
}

export function startReader(bus, inbox) {
  const done = join(inbox, "done");
  mkdirSync(done, { recursive: true });
  const pending = new Map();
  watch(inbox, (event, name) => {
    if (!name || !name.endsWith(".csv")) return;
    // fs.watch prévient souvent deux fois : on attend que le fichier se calme
    clearTimeout(pending.get(name));
    pending.set(name, setTimeout(() => {
      pending.delete(name);
      const path = join(inbox, name);
      if (!existsSync(path)) return;
      try {
        const books = parseBooks(readFileSync(path, "utf8"), name);
        renameSync(path, join(done, name));
        bus.emit("parsed", { file: name, books });
      } catch (error) {
        renameSync(path, join(done, name));
        bus.emit("error", error);
      }
    }, 200));
  });
}
```

`enricher.mjs` :

```javascript
// enricher.mjs : écoute « parsed », émet « enriched » (sans appel à l'API pour l'instant)
export function startEnricher(bus) {
  bus.on("parsed", ({ file, books }) => {
    const results = books.map(({ title, author }) => ({ title, author, found: false }));
    bus.emit("enriched", { file, books: results });
  });
}
```

`writer.mjs` :

```javascript
// writer.mjs : écoute « enriched », écrit le JSON dans le dossier de sortie, émet « written »
import { writeFileSync } from "node:fs";
import { join, basename } from "node:path";

export function startWriter(bus, out) {
  bus.on("enriched", ({ file, books }) => {
    const path = join(out, `${basename(file, ".csv")}.json`);
    writeFileSync(path, JSON.stringify(books, null, 2) + "\n");
    bus.emit("written", { path });
  });
}
```

Pour écrire ces fichiers d'un coup depuis le terminal, ce bloc les remplace par la solution :

```bash
mkdir -p ~/byte-layers/node/inbox-watcher
cat > ~/byte-layers/node/inbox-watcher/main.mjs <<'EOF'
// main.mjs : branche les trois modules sur un même bus d'événements
import { EventEmitter } from "node:events";
import { mkdirSync } from "node:fs";
import { startReader } from "./reader.mjs";
import { startEnricher } from "./enricher.mjs";
import { startWriter } from "./writer.mjs";

const [inbox = "inbox", out = "out"] = process.argv.slice(2);
mkdirSync(inbox, { recursive: true });
mkdirSync(out, { recursive: true });

const bus = new EventEmitter();
bus.on("error", (error) => console.error(`erreur : ${error.message}`));
bus.on("parsed", ({ file, books }) => console.error(`lu : ${file} (${books.length} livres)`));
bus.on("written", ({ path }) => console.error(`écrit : ${path}`));

startWriter(bus, out);
startEnricher(bus);
startReader(bus, inbox);
console.error(`Surveille ${inbox}/, écrit dans ${out}/ (Ctrl+C pour arrêter)`);
EOF
cat > ~/byte-layers/node/inbox-watcher/reader.mjs <<'EOF'
// reader.mjs : surveille le dossier d'arrivée, lit chaque CSV, émet « parsed »
import { watch, readFileSync, existsSync, mkdirSync, renameSync } from "node:fs";
import { join } from "node:path";

function parseBooks(text, file) {
  const lines = text.replace(/^﻿/, "").split(/\r?\n/).filter((line) => line.trim() !== "");
  const header = (lines[0] ?? "").split(",").map((name) => name.trim().toLowerCase());
  const titleAt = header.indexOf("title");
  const authorAt = header.indexOf("author");
  return lines.slice(1).map((line) => {
    const fields = line.split(",").map((field) => field.trim());
    return { title: fields[titleAt], author: fields[authorAt] };
  });
}

export function startReader(bus, inbox) {
  const done = join(inbox, "done");
  mkdirSync(done, { recursive: true });
  const pending = new Map();
  watch(inbox, (event, name) => {
    if (!name || !name.endsWith(".csv")) return;
    // fs.watch prévient souvent deux fois : on attend que le fichier se calme
    clearTimeout(pending.get(name));
    pending.set(name, setTimeout(() => {
      pending.delete(name);
      const path = join(inbox, name);
      if (!existsSync(path)) return;
      try {
        const books = parseBooks(readFileSync(path, "utf8"), name);
        renameSync(path, join(done, name));
        bus.emit("parsed", { file: name, books });
      } catch (error) {
        renameSync(path, join(done, name));
        bus.emit("error", error);
      }
    }, 200));
  });
}
EOF
cat > ~/byte-layers/node/inbox-watcher/enricher.mjs <<'EOF'
// enricher.mjs : écoute « parsed », émet « enriched » (sans appel à l'API pour l'instant)
export function startEnricher(bus) {
  bus.on("parsed", ({ file, books }) => {
    const results = books.map(({ title, author }) => ({ title, author, found: false }));
    bus.emit("enriched", { file, books: results });
  });
}
EOF
cat > ~/byte-layers/node/inbox-watcher/writer.mjs <<'EOF'
// writer.mjs : écoute « enriched », écrit le JSON dans le dossier de sortie, émet « written »
import { writeFileSync } from "node:fs";
import { join, basename } from "node:path";

export function startWriter(bus, out) {
  bus.on("enriched", ({ file, books }) => {
    const path = join(out, `${basename(file, ".csv")}.json`);
    writeFileSync(path, JSON.stringify(books, null, 2) + "\n");
    bus.emit("written", { path });
  });
}
EOF
```
````

# Tâche 2 : un CSV déposé devient un JSON enrichi

## Ce qu'il faut faire

<!-- goal: implement, connect, run -->

L'enrichisseur, `enricher.mjs`, interroge maintenant Open Library pour chaque livre du fichier reçu ; l'écrivain écrit déjà le résultat.

**Critères :**

- un CSV déposé dans le dossier d'arrivée donne, dans le dossier de sortie, un JSON du même nom ;
- chaque livre trouvé a `found: true`, `matchedTitle`, `workKey`, `firstPublishYear` et `isbn`, comme dans le tableau des champs ;
- un livre introuvable reste dans le JSON, avec `found: false` ;
- le programme continue de surveiller après avoir écrit.

```hint
La recherche est celle du lab Open Library : `URLSearchParams` avec `title`, `author`, `fields` et `limit=1`, `fetch` de `${BASE_URL}/search.json?…` avec l'en-tête `User-Agent` et `AbortSignal.timeout`, puis `docs[0] ?? null`.
```

```hint
L'écouteur de `parsed` peut être une fonction `async` : il attend chaque réponse avant de chercher le livre suivant, et n'émet `enriched` qu'une fois tous les livres du fichier traités.
```

```verify
# 02-pipeline.sh : Un CSV déposé devient un JSON enrichi (poids : 4)
D=~/byte-layers/node/inbox-watcher
command -v node >/dev/null 2>&1 || { echo "Node.js est introuvable : installez Node.js 24."; exit 1; }
for f in main.mjs reader.mjs enricher.mjs writer.mjs; do
  [ -f "$D/$f" ] || { echo "Attendu : $D/$f. Trouvé : rien. À regarder : les quatre fichiers du rendu attendu."; exit 1; }
done
T=$(mktemp -d)
trap 'kill $MAIN $FAKE 2>/dev/null; wait $MAIN $FAKE 2>/dev/null; rm -rf "$T"' EXIT
cat > "$T/fake.mjs" <<'EOF'
// Faux Open Library : réponses enregistrées le 2026-11-30, journal des requêtes
import { createServer } from "node:http";
import { appendFileSync } from "node:fs";
const DOCS = {
  "dune": { key: "/works/OL893414W", title: "Dune", author_name: ["Frank Herbert"], first_publish_year: 1965, isbn: ["2266320548"] },
  "hypérion": { key: "/works/OL1963268W", title: "Hyperion", author_name: ["Dan Simmons"], first_publish_year: 1989, isbn: ["8374805579"] },
  "les fourmis": { key: "/works/OL136531W", title: "Les fourmis", author_name: ["Bernard Werber"], first_publish_year: 1991, isbn: ["2226052577"] },
  "fondation": { key: "/works/OL32890850W", title: "Prélude à Fondation", author_name: ["Isaac Asimov"], first_publish_year: 1989, isbn: ["9782266256988"] },
};
createServer((req, res) => {
  const url = new URL(req.url, "http://localhost");
  const title = url.searchParams.get("title") ?? "";
  const start = Date.now();
  setTimeout(() => {
    appendFileSync(process.argv[3], JSON.stringify({ start, end: Date.now(), ua: req.headers["user-agent"] ?? "", title }) + "\n");
    const doc = url.pathname === "/search.json" ? DOCS[title.toLowerCase()] : undefined;
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ numFound: doc ? 1 : 0, start: 0, docs: doc ? [doc] : [] }));
  }, 150);
}).listen(Number(process.argv[2]), "127.0.0.1");
EOF
node "$T/fake.mjs" 3026 "$T/requests.log" & FAKE=$!
mkdir -p "$T/inbox" "$T/out" && touch "$T/requests.log"
(cd "$D" && OPENLIBRARY_URL=http://127.0.0.1:3026 exec node main.mjs "$T/inbox" "$T/out") 2> "$T/main.err" & MAIN=$!
sleep 1
kill -0 $MAIN 2>/dev/null || { echo "Attendu : main.mjs qui tourne et surveille. Trouvé : il s'est arrêté. À regarder :"; head -5 "$T/main.err"; exit 1; }
# Attend un fichier de sortie, 20 s au plus
wait_for() { for _ in $(seq 1 40); do [ -s "$1" ] && return 0; sleep 0.5; done; return 1; }
printf 'title,author\nDune,Frank Herbert\nHypérion,Dan Simmons\nUn livre qui n existe pas,Personne\n' > "$T/lot-1.csv"
cp "$T/lot-1.csv" "$T/inbox/lot-1.csv"
wait_for "$T/out/lot-1.json" || { echo "Attendu : $T/out/lot-1.json, 20 s après le dépôt de lot-1.csv. Trouvé : rien. À regarder, la sortie d'erreur de main.mjs :"; head -8 "$T/main.err"; exit 1; }
sleep 0.5
node - "$T/out/lot-1.json" <<'EOF' || exit 1
const fs = require("fs");
let data;
try { data = JSON.parse(fs.readFileSync(process.argv[2], "utf8")); }
catch (e) { console.log("Attendu : out/lot-1.json, un JSON valide. Trouvé : " + e.message); process.exit(1); }
if (!Array.isArray(data) || data.length !== 3) { console.log("Attendu : un tableau de 3 livres. Trouvé : " + (Array.isArray(data) ? data.length + " élément(s)" : typeof data) + "."); process.exit(1); }
const dune = data.find((b) => b.title === "Dune");
if (!dune || dune.found !== true || dune.workKey !== "/works/OL893414W" || dune.firstPublishYear !== 1965 || dune.isbn !== "2266320548") {
  console.log("Attendu : Dune avec found: true, workKey /works/OL893414W, firstPublishYear 1965, isbn 2266320548. Trouvé : " + JSON.stringify(dune)); process.exit(1);
}
const none = data.find((b) => b.title === "Un livre qui n existe pas");
if (!none || none.found !== false) { console.log("Attendu : le livre introuvable gardé, avec found: false. Trouvé : " + JSON.stringify(none)); process.exit(1); }
EOF
kill -0 $MAIN 2>/dev/null || { echo "Attendu : main.mjs qui continue de surveiller après un fichier. Trouvé : il s'est arrêté."; exit 1; }
echo "Objectif 2 (4 points) : le CSV déposé dans inbox/ devient out/lot-1.json, enrichi, et le programme continue de surveiller."
```

````solution
Le fichier qui change à cette étape, puis le bloc qui les écrit d'un coup depuis le terminal.

`enricher.mjs` :

```javascript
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
```

Pour écrire ces fichiers d'un coup depuis le terminal, ce bloc les remplace par la solution :

```bash
mkdir -p ~/byte-layers/node/inbox-watcher
cat > ~/byte-layers/node/inbox-watcher/enricher.mjs <<'EOF'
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
EOF
```
````

Une fois le contrôle passé, essayez le programme sur le vrai Open Library : le bloc suivant le lance en arrière-plan, dépose une liste de deux livres dans `inbox/`, attend cinq secondes, arrête le programme et affiche le JSON écrit. Il demande le réseau ; sans réseau, la sortie d'erreur montre une erreur par livre.

```exec
cd ~/byte-layers/node/inbox-watcher; node main.mjs inbox out & sleep 1; printf 'title,author\nDune,Frank Herbert\nLes Fourmis,Bernard Werber\n' > inbox/essai.csv; sleep 5; kill $!; cat out/essai.json || echo "Pas de JSON écrit : lisez les messages du programme."
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `node main.mjs inbox out &` | lance le programme en arrière-plan : il surveille `inbox/` pendant que la suite de la commande s'exécute |
> | `printf '…' > inbox/essai.csv` | dépose une liste de deux livres dans le dossier surveillé |
> | `sleep 5; kill $!` | laisse cinq secondes au programme, puis l'arrête ; `$!` est le numéro du dernier programme lancé en arrière-plan |
> | `cat out/essai.json \|\| echo …` | affiche le JSON écrit par `writer.mjs`, ou un message s'il n'y en a pas |

# Tâche 3 : une requête à la fois, même pour deux fichiers

## Ce qu'il faut faire

<!-- goal: implement, run -->

Deux bibliothèques déposent leur liste dans la même seconde. Chaque fichier déclenche son écouteur `parsed`, et si chacun interroge l'API de son côté, deux requêtes partent en même temps : exactement ce qu'Open Library demande d'éviter. C'est à `enricher.mjs` de l'empêcher.

**Critères :**

- deux fichiers déposés ensemble donnent leurs deux JSON ;
- l'API reçoit une requête par livre, ni plus (un fichier annoncé deux fois par `fs.watch` ne doit pas être traité deux fois), ni moins ;
- jamais deux requêtes en même temps, y compris entre deux fichiers, et au moins une seconde entre la réponse à une requête et l'envoi de la suivante ;
- chaque requête porte un `User-Agent` avec le nom du programme et une adresse e-mail.

```hint
Le problème n'est pas dans la boucle sur les livres d'un fichier, qui attend déjà chaque réponse : il est entre deux appels de l'écouteur `parsed`, qui tournent en même temps. Il faut une file d'attente commune à tous les fichiers.
```

```hint
Une promesse partagée par tous les appels de l'écouteur peut servir de file d'attente : chaque fichier enchaîne son travail derrière celui du précédent avec `then`. La pause, elle, ne dépend plus du rang du livre dans son fichier, mais du fait qu'une requête a déjà été envoyée.
```

```verify
# 03-polite.sh : Poli avec l'API, même pour deux fichiers à la fois (poids : 2)
D=~/byte-layers/node/inbox-watcher
command -v node >/dev/null 2>&1 || { echo "Node.js est introuvable : installez Node.js 24."; exit 1; }
for f in main.mjs reader.mjs enricher.mjs writer.mjs; do
  [ -f "$D/$f" ] || { echo "Attendu : $D/$f. Trouvé : rien. À regarder : les quatre fichiers du rendu attendu."; exit 1; }
done
T=$(mktemp -d)
trap 'kill $MAIN $FAKE 2>/dev/null; wait $MAIN $FAKE 2>/dev/null; rm -rf "$T"' EXIT
cat > "$T/fake.mjs" <<'EOF'
// Faux Open Library : réponses enregistrées le 2026-11-30, journal des requêtes
import { createServer } from "node:http";
import { appendFileSync } from "node:fs";
const DOCS = {
  "dune": { key: "/works/OL893414W", title: "Dune", author_name: ["Frank Herbert"], first_publish_year: 1965, isbn: ["2266320548"] },
  "hypérion": { key: "/works/OL1963268W", title: "Hyperion", author_name: ["Dan Simmons"], first_publish_year: 1989, isbn: ["8374805579"] },
  "les fourmis": { key: "/works/OL136531W", title: "Les fourmis", author_name: ["Bernard Werber"], first_publish_year: 1991, isbn: ["2226052577"] },
  "fondation": { key: "/works/OL32890850W", title: "Prélude à Fondation", author_name: ["Isaac Asimov"], first_publish_year: 1989, isbn: ["9782266256988"] },
};
createServer((req, res) => {
  const url = new URL(req.url, "http://localhost");
  const title = url.searchParams.get("title") ?? "";
  const start = Date.now();
  setTimeout(() => {
    appendFileSync(process.argv[3], JSON.stringify({ start, end: Date.now(), ua: req.headers["user-agent"] ?? "", title }) + "\n");
    const doc = url.pathname === "/search.json" ? DOCS[title.toLowerCase()] : undefined;
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ numFound: doc ? 1 : 0, start: 0, docs: doc ? [doc] : [] }));
  }, 150);
}).listen(Number(process.argv[2]), "127.0.0.1");
EOF
node "$T/fake.mjs" 3027 "$T/requests.log" & FAKE=$!
mkdir -p "$T/inbox" "$T/out" && touch "$T/requests.log"
(cd "$D" && OPENLIBRARY_URL=http://127.0.0.1:3027 exec node main.mjs "$T/inbox" "$T/out") 2> "$T/main.err" & MAIN=$!
sleep 1
kill -0 $MAIN 2>/dev/null || { echo "Attendu : main.mjs qui tourne et surveille. Trouvé : il s'est arrêté. À regarder :"; head -5 "$T/main.err"; exit 1; }
# Attend un fichier de sortie, 20 s au plus
wait_for() { for _ in $(seq 1 40); do [ -s "$1" ] && return 0; sleep 0.5; done; return 1; }
printf 'title,author\nDune,Frank Herbert\nHypérion,Dan Simmons\n' > "$T/lot-a.csv"
printf 'title,author\nLes Fourmis,Bernard Werber\nFondation,Isaac Asimov\n' > "$T/lot-b.csv"
cp "$T/lot-a.csv" "$T/lot-b.csv" "$T/inbox/"
wait_for "$T/out/lot-a.json" && wait_for "$T/out/lot-b.json" || { echo "Attendu : out/lot-a.json et out/lot-b.json, pour deux fichiers déposés ensemble. Trouvé :"; ls "$T/out"; head -5 "$T/main.err"; exit 1; }
sleep 1
node - "$T/requests.log" <<'EOF'
const lines = require("fs").readFileSync(process.argv[2], "utf8").trim().split("\n").filter(Boolean).map(JSON.parse);
lines.sort((a, b) => a.start - b.start);
const titles = lines.map((l) => l.title);
if (lines.length !== 4) { console.log("Attendu : 4 requêtes, une par livre. Trouvé : " + lines.length + " (" + titles.join(", ") + "). À regarder : un fichier traité deux fois (fs.watch prévient souvent deux fois)."); process.exit(1); }
const ua = lines[0].ua;
if (!/@/.test(ua) || /^node$/i.test(ua)) { console.log("Attendu : un en-tête User-Agent avec le nom de l'outil et une adresse e-mail. Trouvé : « " + ua + " »."); process.exit(1); }
for (let i = 1; i < lines.length; i++) {
  if (lines[i].start < lines[i - 1].end) { console.log("Attendu : une requête à la fois. Trouvé : « " + lines[i].title + " » envoyée avant la réponse à « " + lines[i - 1].title + " ». À regarder : deux fichiers arrivés ensemble passent par une même file d'attente."); process.exit(1); }
  const gap = lines[i].start - lines[i - 1].end;
  if (gap < 900) { console.log("Attendu : une pause d'au moins une seconde entre deux requêtes. Trouvé : " + gap + " ms entre « " + lines[i - 1].title + " » et « " + lines[i].title + " »."); process.exit(1); }
}
console.log("Objectif 3 (2 points) : 4 requêtes pour 4 livres, une à la fois, à plus d'une seconde d'écart, avec un User-Agent qui identifie l'outil.");
EOF
```

````solution
Le fichier qui change à cette étape, puis le bloc qui les écrit d'un coup depuis le terminal.

`enricher.mjs` :

```javascript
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
```

Pour écrire ces fichiers d'un coup depuis le terminal, ce bloc les remplace par la solution :

```bash
mkdir -p ~/byte-layers/node/inbox-watcher
cat > ~/byte-layers/node/inbox-watcher/enricher.mjs <<'EOF'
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
EOF
```
````

# Tâche 4 : un fichier refusé n'arrête rien

## Ce qu'il faut faire

<!-- goal: implement, run -->

Une bibliothèque envoie un export de tableur, avec des points-virgules et des colonnes `titre` et `auteur`. Le programme ne sait pas le lire, et ce n'est pas grave : le lecteur, `reader.mjs`, doit le dire et le programme continuer à surveiller.

**Critères :**

- un CSV sans colonnes `title` et `author` ne donne aucun JSON ;
- un message sur la sortie d'erreur nomme le fichier refusé ;
- le programme tourne toujours, et le fichier suivant est traité normalement.

```hint
Le lecteur vérifie l'en-tête avant de lire les livres : `header.indexOf("title")` vaut `-1` si la colonne manque. Dans ce cas, il lève une `Error` qui nomme le fichier, rattrapée par le `try … catch` qui entoure la lecture.
```

```hint
Un fichier refusé doit quitter le dossier surveillé, comme un fichier traité, sinon une nouvelle annonce de `fs.watch` le relirait. Et le bus a un événement fait pour annoncer un problème sans arrêter le programme, pourvu que quelqu'un l'écoute.
```

```verify
# 04-errors.sh : Un fichier refusé n'arrête rien (poids : 2)
D=~/byte-layers/node/inbox-watcher
command -v node >/dev/null 2>&1 || { echo "Node.js est introuvable : installez Node.js 24."; exit 1; }
for f in main.mjs reader.mjs enricher.mjs writer.mjs; do
  [ -f "$D/$f" ] || { echo "Attendu : $D/$f. Trouvé : rien. À regarder : les quatre fichiers du rendu attendu."; exit 1; }
done
T=$(mktemp -d)
trap 'kill $MAIN $FAKE 2>/dev/null; wait $MAIN $FAKE 2>/dev/null; rm -rf "$T"' EXIT
cat > "$T/fake.mjs" <<'EOF'
// Faux Open Library : réponses enregistrées le 2026-11-30, journal des requêtes
import { createServer } from "node:http";
import { appendFileSync } from "node:fs";
const DOCS = {
  "dune": { key: "/works/OL893414W", title: "Dune", author_name: ["Frank Herbert"], first_publish_year: 1965, isbn: ["2266320548"] },
  "hypérion": { key: "/works/OL1963268W", title: "Hyperion", author_name: ["Dan Simmons"], first_publish_year: 1989, isbn: ["8374805579"] },
  "les fourmis": { key: "/works/OL136531W", title: "Les fourmis", author_name: ["Bernard Werber"], first_publish_year: 1991, isbn: ["2226052577"] },
  "fondation": { key: "/works/OL32890850W", title: "Prélude à Fondation", author_name: ["Isaac Asimov"], first_publish_year: 1989, isbn: ["9782266256988"] },
};
createServer((req, res) => {
  const url = new URL(req.url, "http://localhost");
  const title = url.searchParams.get("title") ?? "";
  const start = Date.now();
  setTimeout(() => {
    appendFileSync(process.argv[3], JSON.stringify({ start, end: Date.now(), ua: req.headers["user-agent"] ?? "", title }) + "\n");
    const doc = url.pathname === "/search.json" ? DOCS[title.toLowerCase()] : undefined;
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ numFound: doc ? 1 : 0, start: 0, docs: doc ? [doc] : [] }));
  }, 150);
}).listen(Number(process.argv[2]), "127.0.0.1");
EOF
node "$T/fake.mjs" 3028 "$T/requests.log" & FAKE=$!
mkdir -p "$T/inbox" "$T/out" && touch "$T/requests.log"
(cd "$D" && OPENLIBRARY_URL=http://127.0.0.1:3028 exec node main.mjs "$T/inbox" "$T/out") 2> "$T/main.err" & MAIN=$!
sleep 1
kill -0 $MAIN 2>/dev/null || { echo "Attendu : main.mjs qui tourne et surveille. Trouvé : il s'est arrêté. À regarder :"; head -5 "$T/main.err"; exit 1; }
# Attend un fichier de sortie, 20 s au plus
wait_for() { for _ in $(seq 1 40); do [ -s "$1" ] && return 0; sleep 0.5; done; return 1; }
printf 'titre;auteur\nDune;Frank Herbert\n' > "$T/casse.csv"
cp "$T/casse.csv" "$T/inbox/casse.csv"
sleep 2
kill -0 $MAIN 2>/dev/null || { echo "Attendu : main.mjs toujours en marche après un CSV sans colonnes title et author. Trouvé : il s'est arrêté. À regarder :"; tail -5 "$T/main.err"; exit 1; }
grep -q "casse" "$T/main.err" || { echo "Attendu : un message sur la sortie d'erreur qui nomme casse.csv. Trouvé :"; head -5 "$T/main.err"; exit 1; }
[ -e "$T/out/casse.json" ] && { echo "Attendu : aucun JSON pour un fichier refusé. Trouvé : out/casse.json."; exit 1; }
printf 'title,author\nLes Fourmis,Bernard Werber\n' > "$T/apres.csv"
cp "$T/apres.csv" "$T/inbox/apres.csv"
wait_for "$T/out/apres.json" || { echo "Attendu : out/apres.json, déposé après le fichier refusé. Trouvé : rien."; exit 1; }
echo "Objectif 4 (2 points) : casse.csv est refusé avec un message, et le fichier suivant est traité."
```

````solution
Le fichier qui change à cette étape, puis le bloc qui les écrit d'un coup depuis le terminal.

`reader.mjs` :

```javascript
// reader.mjs : surveille le dossier d'arrivée, lit chaque CSV, émet « parsed »
import { watch, readFileSync, existsSync, mkdirSync, renameSync } from "node:fs";
import { join } from "node:path";

function parseBooks(text, file) {
  const lines = text.replace(/^﻿/, "").split(/\r?\n/).filter((line) => line.trim() !== "");
  const header = (lines[0] ?? "").split(",").map((name) => name.trim().toLowerCase());
  const titleAt = header.indexOf("title");
  const authorAt = header.indexOf("author");
  if (titleAt < 0 || authorAt < 0) throw new Error(`${file} : il faut les colonnes title et author`);
  return lines.slice(1).map((line) => {
    const fields = line.split(",").map((field) => field.trim());
    return { title: fields[titleAt], author: fields[authorAt] };
  });
}

export function startReader(bus, inbox) {
  const done = join(inbox, "done");
  mkdirSync(done, { recursive: true });
  const pending = new Map();
  watch(inbox, (event, name) => {
    if (!name || !name.endsWith(".csv")) return;
    // fs.watch prévient souvent deux fois : on attend que le fichier se calme
    clearTimeout(pending.get(name));
    pending.set(name, setTimeout(() => {
      pending.delete(name);
      const path = join(inbox, name);
      if (!existsSync(path)) return;
      try {
        const books = parseBooks(readFileSync(path, "utf8"), name);
        renameSync(path, join(done, name));
        bus.emit("parsed", { file: name, books });
      } catch (error) {
        renameSync(path, join(done, name));
        bus.emit("error", error);
      }
    }, 200));
  });
}
```

Pour écrire ces fichiers d'un coup depuis le terminal, ce bloc les remplace par la solution :

```bash
mkdir -p ~/byte-layers/node/inbox-watcher
cat > ~/byte-layers/node/inbox-watcher/reader.mjs <<'EOF'
// reader.mjs : surveille le dossier d'arrivée, lit chaque CSV, émet « parsed »
import { watch, readFileSync, existsSync, mkdirSync, renameSync } from "node:fs";
import { join } from "node:path";

function parseBooks(text, file) {
  const lines = text.replace(/^﻿/, "").split(/\r?\n/).filter((line) => line.trim() !== "");
  const header = (lines[0] ?? "").split(",").map((name) => name.trim().toLowerCase());
  const titleAt = header.indexOf("title");
  const authorAt = header.indexOf("author");
  if (titleAt < 0 || authorAt < 0) throw new Error(`${file} : il faut les colonnes title et author`);
  return lines.slice(1).map((line) => {
    const fields = line.split(",").map((field) => field.trim());
    return { title: fields[titleAt], author: fields[authorAt] };
  });
}

export function startReader(bus, inbox) {
  const done = join(inbox, "done");
  mkdirSync(done, { recursive: true });
  const pending = new Map();
  watch(inbox, (event, name) => {
    if (!name || !name.endsWith(".csv")) return;
    // fs.watch prévient souvent deux fois : on attend que le fichier se calme
    clearTimeout(pending.get(name));
    pending.set(name, setTimeout(() => {
      pending.delete(name);
      const path = join(inbox, name);
      if (!existsSync(path)) return;
      try {
        const books = parseBooks(readFileSync(path, "utf8"), name);
        renameSync(path, join(done, name));
        bus.emit("parsed", { file: name, books });
      } catch (error) {
        renameSync(path, join(done, name));
        bus.emit("error", error);
      }
    }, 200));
  });
}
EOF
```
````

> ⚖️ **Limites.** Le programme ne voit que ce qui arrive pendant qu'il tourne : un CSV déposé pendant un arrêt reste dans `inbox/` et n'est jamais traité, puisque `fs.watch` ne prévient que des changements. Au démarrage, il faudrait donc traiter les fichiers déjà présents. De même, la file d'attente vit en mémoire : un arrêt pendant un traitement perd les fichiers en attente, alors qu'ils sont déjà rangés dans `done/`. Un programme de production les déplacerait seulement une fois leur JSON écrit.
