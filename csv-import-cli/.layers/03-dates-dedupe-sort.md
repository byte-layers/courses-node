---
title: "03 - Une seule forme de date, sans doublons, dans l'ordre"
description: "Ramener les trois formats de date à AAAA-MM-JJ en rejetant les dates impossibles, retirer les emprunts en double malgré une majuscule de différence, trier par date ou par titre selon --sort, et écrire les emprunts avec leurs cinq clés."
---

Les lignes sont lues, mais pas encore prêtes à importer : leurs dates ont trois formats, deux emprunts sont en double, et l'ordre est celui des fichiers. Le logiciel qui reçoit le JSON attend une date `AAAA-MM-JJ`, un emprunt une seule fois, et l'ordre demandé par `--sort`.

## 03.1 - Ramener toutes les dates à `AAAA-MM-JJ`

<!-- goal: implement -->

Les trois exports écrivent la date de trois façons, et deux pièges s'y cachent :

| Bibliothèque | Date dans l'export | Date attendue |
|---|---|---|
| Centre | `2026-11-03` | `2026-11-03` |
| Tanneurs | `07/11/2026`, `8/11/2026`, ou rien | `2026-11-07`, `2026-11-08`, rejetée |
| Lardenne | `2026-11-01T10:24:00`, `2026-11-31T09:00:00` | `2026-11-01`, rejetée |

Le 31 novembre n'existe pas, et JavaScript ne le refuse pas : `new Date(Date.UTC(2026, 10, 31))` donne le 1er décembre, sans erreur. Pour savoir si une date existe, on la construit, puis on vérifie que le mois et le jour obtenus sont ceux qu'on a donnés. Les mois de `Date.UTC` commencent à 0 : novembre est le mois 10.

🚧 **À écrire** : dans `import.mjs`, une fonction **`normalizeDate(value)`** qui rend la date au format `AAAA-MM-JJ`, ou `null` si elle est illisible ou impossible. Deux expressions régulières reconnaissent les formats : `/^(\d{4})-(\d{2})-(\d{2})/` (année d'abord, ce qui suit le jour est ignoré) et `/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/` (jour d'abord). Puis, dans la boucle sur les fichiers, remplacez `rows` par un tableau **`loans`** : pour chaque ligne, une date `null` est rejetée avec `reject` et un message qui donne le fichier, la ligne et la valeur ; sinon, l'emprunt est ajouté avec ses cinq clés, dans cet ordre : `{ library, card, title, author, loanedOn }`, sans `line`. Écrivez enfin `loans` sur stdout, à la place de `rows`.

📖 [`String.prototype.match` (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/String/match) · [`Date.UTC` et ses mois comptés à partir de 0 (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Date/UTC) · [`Date.prototype.toISOString` (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Date/toISOString)

```hint
`const match = value.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);` rend `null` ou un tableau dont les cases 1 à 3 sont les nombres trouvés, en texte : `match.map(Number)` les convertit. Une fois la date construite : `if (date.getUTCMonth() !== month - 1 || date.getUTCDate() !== day) return null;`, puis `date.toISOString().slice(0, 10)` donne `AAAA-MM-JJ`.
```

Le contrôle lance l'outil sur les trois exports et lit les emprunts obtenus, avant dédoublonnage : 11, toutes les dates au même format.

```verify
cd ~/byte-layers/node/csv-import 2>/dev/null && [ -f import.mjs ] || { echo "Il n'y a pas de import.mjs dans ~/byte-layers/node/csv-import : commencez par l'étape 01."; exit 1; }
node import.mjs data/centre.csv data/tanneurs.csv data/lardenne.csv > /tmp/csv-import-dates.json 2> /tmp/csv-import-err.txt || { echo "L'outil échoue sur les trois exports. Sa sortie d'erreur :"; head -5 /tmp/csv-import-err.txt; exit 1; }
node -e '
const fail = (m) => { console.log(m); process.exit(1); };
let loans; try { loans = JSON.parse(require("fs").readFileSync("/tmp/csv-import-dates.json", "utf8")); } catch { fail("La sortie standard doit être le tableau loans, en JSON."); }
if (!Array.isArray(loans)) fail("La sortie standard doit être un tableau JSON.");
if (loans.length !== 11) fail(`Attendu 11 emprunts (13 lignes lues, moins 2 dates rejetées ; les doublons viennent en 03.2), trouvé ${loans.length}.`);
const bad = loans.find((l) => !/^\d{4}-\d{2}-\d{2}$/.test(l.loanedOn));
if (bad) fail(`Une date n est pas au format AAAA-MM-JJ : ${JSON.stringify(bad)}`);
const keys = JSON.stringify(Object.keys(loans[0]));
if (keys !== JSON.stringify(["library", "card", "title", "author", "loanedOn"])) fail(`Attendu les clés library, card, title, author, loanedOn, dans cet ordre, trouvé ${keys}.`);
if (!loans.some((l) => l.card === "T-0233" && l.loanedOn === "2026-11-08")) fail("Fondation, aux Tanneurs (8/11/2026), doit donner 2026-11-08.");
' || exit 1
grep -q "tanneurs.csv:4" /tmp/csv-import-err.txt && grep -q "lardenne.csv:5" /tmp/csv-import-err.txt || { echo "Les dates rejetées (tanneurs.csv:4, sans date, et lardenne.csv:5, le 31 novembre) doivent être annoncées sur stderr."; exit 1; }
echo "11 emprunts, toutes les dates au format AAAA-MM-JJ, deux dates rejetées."
```

````solution
`import.mjs` :

```javascript
// import.mjs : fusionne des exports CSV d'emprunts en un JSON à importer
import { parseArgs } from "node:util";
import { readFileSync } from "node:fs";
import { basename } from "node:path";

const USAGE = `Usage : node import.mjs [options] <fichier.csv>...

Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.

Options :
  --sort <champ>  tri des emprunts : date (par défaut) ou title
  -h, --help      affiche cette aide`;

// Les noms de colonnes de chaque bibliothèque, vers ceux du JSON
const COLUMNS = {
  "titre": "title",
  "auteur": "author",
  "date_emprunt": "loanedOn",
  "date": "loanedOn",
  "emprunte_le": "loanedOn",
  "carte": "card",
  "n° carte": "card",
};

function readArgs() {
  try {
    return parseArgs({
      allowPositionals: true,
      options: {
        sort: { type: "string", default: "date" },
        help: { type: "boolean", short: "h" },
      },
    });
  } catch (error) {
    console.error(`Erreur : ${error.message}\n\n${USAGE}`);
    process.exit(1);
  }
}

function readCsv(path, report) {
  let text;
  try {
    text = readFileSync(path, "utf8");
  } catch {
    console.error(`Erreur : impossible de lire ${path}`);
    process.exit(1);
  }
  if (text.startsWith("﻿")) text = text.slice(1);
  const lines = text.split(/\r?\n/);
  const separator = lines[0].includes(";") ? ";" : ",";
  const header = lines[0].split(separator).map((name) => COLUMNS[name.trim().toLowerCase()]);
  const library = basename(path, ".csv");
  const rows = [];
  for (let i = 1; i < lines.length; i++) {
    if (lines[i].trim() === "") continue;
    report.read++;
    const fields = lines[i].split(separator);
    if (fields.length !== header.length) {
      reject(report, `${library}.csv:${i + 1} : ${fields.length} champs au lieu de ${header.length}`);
      continue;
    }
    const row = { library, line: i + 1 };
    header.forEach((key, k) => { row[key] = fields[k].trim(); });
    rows.push(row);
  }
  return rows;
}

function reject(report, message) {
  report.rejected++;
  console.error(`  rejetée : ${message}`);
}

// 2026-11-03, 2026-11-01T10:24:00 ou 8/11/2026 : rend 2026-11-08, ou null
function normalizeDate(value) {
  let match = value.match(/^(\d{4})-(\d{2})-(\d{2})/);
  let year, month, day;
  if (match) {
    [, year, month, day] = match.map(Number);
  } else {
    match = value.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
    if (!match) return null;
    [, day, month, year] = match.map(Number);
  }
  const date = new Date(Date.UTC(year, month - 1, day));
  if (date.getUTCMonth() !== month - 1 || date.getUTCDate() !== day) return null;
  return date.toISOString().slice(0, 10);
}

const { values, positionals } = readArgs();
if (values.help) {
  console.log(USAGE);
  process.exit(0);
}
if (positionals.length === 0) {
  console.error(`Erreur : aucun fichier CSV donné.\n\n${USAGE}`);
  process.exit(1);
}
if (!["date", "title"].includes(values.sort)) {
  console.error(`Erreur : --sort accepte date ou title, pas « ${values.sort} ».`);
  process.exit(1);
}

let loans = [];
for (const path of positionals) {
  const report = { read: 0, rejected: 0 };
  for (const row of readCsv(path, report)) {
    const loanedOn = normalizeDate(row.loanedOn);
    if (!loanedOn) {
      reject(report, `${row.library}.csv:${row.line} : date « ${row.loanedOn} » illisible`);
      continue;
    }
    const { library, card, title, author } = row;
    loans.push({ library, card, title, author, loanedOn });
  }
}

console.log(JSON.stringify(loans, null, 2));
```

Pour écrire ce fichier d'un coup depuis le terminal, ce bloc le remplace par la solution :

```bash
cat > ~/byte-layers/node/csv-import/import.mjs <<'EOF'
// import.mjs : fusionne des exports CSV d'emprunts en un JSON à importer
import { parseArgs } from "node:util";
import { readFileSync } from "node:fs";
import { basename } from "node:path";

const USAGE = `Usage : node import.mjs [options] <fichier.csv>...

Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.

Options :
  --sort <champ>  tri des emprunts : date (par défaut) ou title
  -h, --help      affiche cette aide`;

// Les noms de colonnes de chaque bibliothèque, vers ceux du JSON
const COLUMNS = {
  "titre": "title",
  "auteur": "author",
  "date_emprunt": "loanedOn",
  "date": "loanedOn",
  "emprunte_le": "loanedOn",
  "carte": "card",
  "n° carte": "card",
};

function readArgs() {
  try {
    return parseArgs({
      allowPositionals: true,
      options: {
        sort: { type: "string", default: "date" },
        help: { type: "boolean", short: "h" },
      },
    });
  } catch (error) {
    console.error(`Erreur : ${error.message}\n\n${USAGE}`);
    process.exit(1);
  }
}

function readCsv(path, report) {
  let text;
  try {
    text = readFileSync(path, "utf8");
  } catch {
    console.error(`Erreur : impossible de lire ${path}`);
    process.exit(1);
  }
  if (text.startsWith("﻿")) text = text.slice(1);
  const lines = text.split(/\r?\n/);
  const separator = lines[0].includes(";") ? ";" : ",";
  const header = lines[0].split(separator).map((name) => COLUMNS[name.trim().toLowerCase()]);
  const library = basename(path, ".csv");
  const rows = [];
  for (let i = 1; i < lines.length; i++) {
    if (lines[i].trim() === "") continue;
    report.read++;
    const fields = lines[i].split(separator);
    if (fields.length !== header.length) {
      reject(report, `${library}.csv:${i + 1} : ${fields.length} champs au lieu de ${header.length}`);
      continue;
    }
    const row = { library, line: i + 1 };
    header.forEach((key, k) => { row[key] = fields[k].trim(); });
    rows.push(row);
  }
  return rows;
}

function reject(report, message) {
  report.rejected++;
  console.error(`  rejetée : ${message}`);
}

// 2026-11-03, 2026-11-01T10:24:00 ou 8/11/2026 : rend 2026-11-08, ou null
function normalizeDate(value) {
  let match = value.match(/^(\d{4})-(\d{2})-(\d{2})/);
  let year, month, day;
  if (match) {
    [, year, month, day] = match.map(Number);
  } else {
    match = value.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
    if (!match) return null;
    [, day, month, year] = match.map(Number);
  }
  const date = new Date(Date.UTC(year, month - 1, day));
  if (date.getUTCMonth() !== month - 1 || date.getUTCDate() !== day) return null;
  return date.toISOString().slice(0, 10);
}

const { values, positionals } = readArgs();
if (values.help) {
  console.log(USAGE);
  process.exit(0);
}
if (positionals.length === 0) {
  console.error(`Erreur : aucun fichier CSV donné.\n\n${USAGE}`);
  process.exit(1);
}
if (!["date", "title"].includes(values.sort)) {
  console.error(`Erreur : --sort accepte date ou title, pas « ${values.sort} ».`);
  process.exit(1);
}

let loans = [];
for (const path of positionals) {
  const report = { read: 0, rejected: 0 };
  for (const row of readCsv(path, report)) {
    const loanedOn = normalizeDate(row.loanedOn);
    if (!loanedOn) {
      reject(report, `${row.library}.csv:${row.line} : date « ${row.loanedOn} » illisible`);
      continue;
    }
    const { library, card, title, author } = row;
    loans.push({ library, card, title, author, loanedOn });
  }
}

console.log(JSON.stringify(loans, null, 2));
EOF
```
````

## 03.2 - Retirer les doublons, puis trier

<!-- goal: implement -->

Deux emprunts sont en double : la ligne 7 du Centre répète la ligne 2, et Lardenne écrit *Hypérion* deux fois, la seconde sans majuscule. Un emprunt est le même s'il a la même carte, le même titre et la même date ; le titre se compare en minuscules.

🚧 **À écrire** : dans `import.mjs`, une fonction **`dedupe(loans)`** qui garde le premier emprunt de chaque clé `carte|titre en minuscules|date`, avec un **`Set`** des clés déjà vues et `filter`. Après la boucle sur les fichiers, appliquez-la, puis triez `loans` avec **`sort`** sur `loanedOn` si `--sort` vaut `date`, sur `title` s'il vaut `title`, en comparant avec `localeCompare(…, "fr")` pour que `L'Étranger` se range avec les L. À égalité, comparez les titres.

📖 [`Set` : `has` et `add` (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Set) · [`Array.prototype.sort` avec une fonction de comparaison (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Array/sort) · [`String.prototype.localeCompare` (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/String/localeCompare)

```hint
`const key = values.sort === "title" ? "title" : "loanedOn";` puis `loans.sort((a, b) => a[key].localeCompare(b[key], "fr") || a.title.localeCompare(b.title, "fr"));`. `localeCompare` rend 0 à égalité, et `||` passe alors à la seconde comparaison.
```

Le contrôle lance l'outil deux fois, avec le tri par défaut puis avec `--sort title`, et lit les emprunts obtenus.

```verify
cd ~/byte-layers/node/csv-import 2>/dev/null && [ -f import.mjs ] || { echo "Il n'y a pas de import.mjs dans ~/byte-layers/node/csv-import : commencez par l'étape 01."; exit 1; }
node import.mjs data/centre.csv data/tanneurs.csv data/lardenne.csv > /tmp/csv-import-date.json 2> /tmp/csv-import-err.txt || { echo "L'outil échoue sur les trois exports. Sa sortie d'erreur :"; head -5 /tmp/csv-import-err.txt; exit 1; }
node import.mjs --sort title data/centre.csv data/tanneurs.csv data/lardenne.csv > /tmp/csv-import-title.json 2>/dev/null || { echo "L'outil échoue avec --sort title."; exit 1; }
node -e '
const fs = require("fs");
const loans = JSON.parse(fs.readFileSync("/tmp/csv-import-date.json", "utf8"));
const byTitle = JSON.parse(fs.readFileSync("/tmp/csv-import-title.json", "utf8"));
const fail = (m) => { console.log(m); process.exit(1); };
if (!Array.isArray(loans)) fail("La sortie standard doit être un tableau JSON.");
if (loans.length !== 9) fail(`Attendu 9 emprunts (13 lignes, moins 2 dates rejetées et 2 doublons), trouvé ${loans.length}.`);
const keys = JSON.stringify(Object.keys(loans[0]));
if (keys !== JSON.stringify(["library", "card", "title", "author", "loanedOn"])) fail(`Attendu les clés library, card, title, author, loanedOn, dans cet ordre, trouvé ${keys}.`);
const bad = loans.find((l) => !/^\d{4}-\d{2}-\d{2}$/.test(l.loanedOn));
if (bad) fail(`Une date n est pas au format AAAA-MM-JJ : ${JSON.stringify(bad)}`);
if (loans.filter((l) => l.title.toLowerCase() === "hypérion").length !== 1) fail("Hypérion doit rester une seule fois : comparez les titres en minuscules dans la clé.");
if (!loans.some((l) => l.card === "T-0233" && l.loanedOn === "2026-11-08")) fail("Fondation, aux Tanneurs (8/11/2026), doit donner 2026-11-08.");
const dates = loans.map((l) => l.loanedOn);
if (dates.join() !== [...dates].sort().join()) fail("Sans --sort, les emprunts doivent être rangés par date : " + dates.join(", "));
const titles = byTitle.map((l) => l.title);
if (titles[0] !== "Dune" || titles[titles.length - 1] !== "Les Fourmis") fail("Avec --sort title : attendu Dune en premier et Les Fourmis en dernier, trouvé " + titles.join(", "));
' || exit 1
grep -q "tanneurs.csv:4" /tmp/csv-import-err.txt && grep -q "lardenne.csv:5" /tmp/csv-import-err.txt || { echo "Les dates rejetées (tanneurs.csv:4, sans date, et lardenne.csv:5, le 31 novembre) doivent être annoncées sur stderr."; exit 1; }
echo "9 emprunts, dates au même format, sans doublons, dans l'ordre demandé."
```

````solution
`import.mjs` :

```javascript
// import.mjs : fusionne des exports CSV d'emprunts en un JSON à importer
import { parseArgs } from "node:util";
import { readFileSync } from "node:fs";
import { basename } from "node:path";

const USAGE = `Usage : node import.mjs [options] <fichier.csv>...

Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.

Options :
  --sort <champ>  tri des emprunts : date (par défaut) ou title
  -h, --help      affiche cette aide`;

// Les noms de colonnes de chaque bibliothèque, vers ceux du JSON
const COLUMNS = {
  "titre": "title",
  "auteur": "author",
  "date_emprunt": "loanedOn",
  "date": "loanedOn",
  "emprunte_le": "loanedOn",
  "carte": "card",
  "n° carte": "card",
};

function readArgs() {
  try {
    return parseArgs({
      allowPositionals: true,
      options: {
        sort: { type: "string", default: "date" },
        help: { type: "boolean", short: "h" },
      },
    });
  } catch (error) {
    console.error(`Erreur : ${error.message}\n\n${USAGE}`);
    process.exit(1);
  }
}

function readCsv(path, report) {
  let text;
  try {
    text = readFileSync(path, "utf8");
  } catch {
    console.error(`Erreur : impossible de lire ${path}`);
    process.exit(1);
  }
  if (text.startsWith("﻿")) text = text.slice(1);
  const lines = text.split(/\r?\n/);
  const separator = lines[0].includes(";") ? ";" : ",";
  const header = lines[0].split(separator).map((name) => COLUMNS[name.trim().toLowerCase()]);
  const library = basename(path, ".csv");
  const rows = [];
  for (let i = 1; i < lines.length; i++) {
    if (lines[i].trim() === "") continue;
    report.read++;
    const fields = lines[i].split(separator);
    if (fields.length !== header.length) {
      reject(report, `${library}.csv:${i + 1} : ${fields.length} champs au lieu de ${header.length}`);
      continue;
    }
    const row = { library, line: i + 1 };
    header.forEach((key, k) => { row[key] = fields[k].trim(); });
    rows.push(row);
  }
  return rows;
}

function reject(report, message) {
  report.rejected++;
  console.error(`  rejetée : ${message}`);
}

// 2026-11-03, 2026-11-01T10:24:00 ou 8/11/2026 : rend 2026-11-08, ou null
function normalizeDate(value) {
  let match = value.match(/^(\d{4})-(\d{2})-(\d{2})/);
  let year, month, day;
  if (match) {
    [, year, month, day] = match.map(Number);
  } else {
    match = value.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
    if (!match) return null;
    [, day, month, year] = match.map(Number);
  }
  const date = new Date(Date.UTC(year, month - 1, day));
  if (date.getUTCMonth() !== month - 1 || date.getUTCDate() !== day) return null;
  return date.toISOString().slice(0, 10);
}

function dedupe(loans) {
  const seen = new Set();
  return loans.filter((loan) => {
    const key = `${loan.card}|${loan.title.toLowerCase()}|${loan.loanedOn}`;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

const { values, positionals } = readArgs();
if (values.help) {
  console.log(USAGE);
  process.exit(0);
}
if (positionals.length === 0) {
  console.error(`Erreur : aucun fichier CSV donné.\n\n${USAGE}`);
  process.exit(1);
}
if (!["date", "title"].includes(values.sort)) {
  console.error(`Erreur : --sort accepte date ou title, pas « ${values.sort} ».`);
  process.exit(1);
}

let loans = [];
for (const path of positionals) {
  const report = { read: 0, rejected: 0 };
  for (const row of readCsv(path, report)) {
    const loanedOn = normalizeDate(row.loanedOn);
    if (!loanedOn) {
      reject(report, `${row.library}.csv:${row.line} : date « ${row.loanedOn} » illisible`);
      continue;
    }
    const { library, card, title, author } = row;
    loans.push({ library, card, title, author, loanedOn });
  }
}

loans = dedupe(loans);
const key = values.sort === "title" ? "title" : "loanedOn";
loans.sort((a, b) => a[key].localeCompare(b[key], "fr") || a.title.localeCompare(b.title, "fr"));

console.log(JSON.stringify(loans, null, 2));
```

Pour écrire ce fichier d'un coup depuis le terminal, ce bloc le remplace par la solution :

```bash
cat > ~/byte-layers/node/csv-import/import.mjs <<'EOF'
// import.mjs : fusionne des exports CSV d'emprunts en un JSON à importer
import { parseArgs } from "node:util";
import { readFileSync } from "node:fs";
import { basename } from "node:path";

const USAGE = `Usage : node import.mjs [options] <fichier.csv>...

Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.

Options :
  --sort <champ>  tri des emprunts : date (par défaut) ou title
  -h, --help      affiche cette aide`;

// Les noms de colonnes de chaque bibliothèque, vers ceux du JSON
const COLUMNS = {
  "titre": "title",
  "auteur": "author",
  "date_emprunt": "loanedOn",
  "date": "loanedOn",
  "emprunte_le": "loanedOn",
  "carte": "card",
  "n° carte": "card",
};

function readArgs() {
  try {
    return parseArgs({
      allowPositionals: true,
      options: {
        sort: { type: "string", default: "date" },
        help: { type: "boolean", short: "h" },
      },
    });
  } catch (error) {
    console.error(`Erreur : ${error.message}\n\n${USAGE}`);
    process.exit(1);
  }
}

function readCsv(path, report) {
  let text;
  try {
    text = readFileSync(path, "utf8");
  } catch {
    console.error(`Erreur : impossible de lire ${path}`);
    process.exit(1);
  }
  if (text.startsWith("﻿")) text = text.slice(1);
  const lines = text.split(/\r?\n/);
  const separator = lines[0].includes(";") ? ";" : ",";
  const header = lines[0].split(separator).map((name) => COLUMNS[name.trim().toLowerCase()]);
  const library = basename(path, ".csv");
  const rows = [];
  for (let i = 1; i < lines.length; i++) {
    if (lines[i].trim() === "") continue;
    report.read++;
    const fields = lines[i].split(separator);
    if (fields.length !== header.length) {
      reject(report, `${library}.csv:${i + 1} : ${fields.length} champs au lieu de ${header.length}`);
      continue;
    }
    const row = { library, line: i + 1 };
    header.forEach((key, k) => { row[key] = fields[k].trim(); });
    rows.push(row);
  }
  return rows;
}

function reject(report, message) {
  report.rejected++;
  console.error(`  rejetée : ${message}`);
}

// 2026-11-03, 2026-11-01T10:24:00 ou 8/11/2026 : rend 2026-11-08, ou null
function normalizeDate(value) {
  let match = value.match(/^(\d{4})-(\d{2})-(\d{2})/);
  let year, month, day;
  if (match) {
    [, year, month, day] = match.map(Number);
  } else {
    match = value.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
    if (!match) return null;
    [, day, month, year] = match.map(Number);
  }
  const date = new Date(Date.UTC(year, month - 1, day));
  if (date.getUTCMonth() !== month - 1 || date.getUTCDate() !== day) return null;
  return date.toISOString().slice(0, 10);
}

function dedupe(loans) {
  const seen = new Set();
  return loans.filter((loan) => {
    const key = `${loan.card}|${loan.title.toLowerCase()}|${loan.loanedOn}`;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

const { values, positionals } = readArgs();
if (values.help) {
  console.log(USAGE);
  process.exit(0);
}
if (positionals.length === 0) {
  console.error(`Erreur : aucun fichier CSV donné.\n\n${USAGE}`);
  process.exit(1);
}
if (!["date", "title"].includes(values.sort)) {
  console.error(`Erreur : --sort accepte date ou title, pas « ${values.sort} ».`);
  process.exit(1);
}

let loans = [];
for (const path of positionals) {
  const report = { read: 0, rejected: 0 };
  for (const row of readCsv(path, report)) {
    const loanedOn = normalizeDate(row.loanedOn);
    if (!loanedOn) {
      reject(report, `${row.library}.csv:${row.line} : date « ${row.loanedOn} » illisible`);
      continue;
    }
    const { library, card, title, author } = row;
    loans.push({ library, card, title, author, loanedOn });
  }
}

loans = dedupe(loans);
const key = values.sort === "title" ? "title" : "loanedOn";
loans.sort((a, b) => a[key].localeCompare(b[key], "fr") || a.title.localeCompare(b.title, "fr"));

console.log(JSON.stringify(loans, null, 2));
EOF
```
````

Lancez l'outil avec le tri par titre, et ne gardez que les titres du JSON :

```exec
cd ~/byte-layers/node/csv-import && node import.mjs --sort title data/*.csv | grep '"title"'
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `data/*.csv` | le shell remplace le motif par les fichiers qui correspondent, dans l'ordre alphabétique : centre, lardenne, tanneurs |
> | `\| grep '"title"'` | le `\|` (*pipe*) envoie la sortie standard de l'outil à `grep`, qui ne garde que les lignes contenant `"title"` ; la sortie d'erreur ne passe pas par le pipe et s'affiche telle quelle |

Le terminal montre d'abord les trois lignes rejetées, sur stderr, puis les neuf titres :

```text
  rejetée : centre.csv:4 : 5 champs au lieu de 4
  rejetée : lardenne.csv:5 : date « 2026-11-31T09:00:00 » illisible
  rejetée : tanneurs.csv:4 : date «  » illisible
    "title": "Dune",
    "title": "Dune",
    "title": "Fondation",
    "title": "Fondation",
    "title": "Hypérion",
    "title": "L'Étranger",
    "title": "La Horde du Contrevent",
    "title": "Le Nom du vent",
    "title": "Les Fourmis",
```

Les deux *Dune* ne sont pas des doublons : deux cartes, deux bibliothèques, deux dates. `localeCompare(…, "fr")` compare comme un dictionnaire français, où une lettre accentuée se range avec la même lettre sans accent ; l'opérateur `<` compare les codes des caractères, et rangerait un titre commençant par `É` après tous ceux qui commencent par `Z`.
