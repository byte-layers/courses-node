---
title: "04 - Le rapport et le code de sortie"
description: "Écrire sur la sortie d'erreur un rapport par fichier et une ligne de bilan, rendre le code 2 quand des lignes ont été rejetées, puis voir un script qui enchaîne s'arrêter sur ce code."
---

L'outil produit le bon JSON. Il reste à le dire : la personne qui le lance doit savoir combien de lignes chaque fichier a donné et combien ont été écartées, et le script qui enchaîne l'import doit pouvoir s'arrêter si quelque chose a été perdu. Cette étape ne donne plus de squelette : vous savez déjà écrire sur stderr et choisir un code de sortie.

## 04.1 - Un rapport par fichier, un bilan, un code qui dit s'il manque des lignes

<!-- goal: implement -->

Le rapport attendu, sur la sortie d'erreur, pour les trois exports :

```text
centre.csv :
  rejetée : centre.csv:4 : 5 champs au lieu de 4
  6 lignes lues, 1 rejetée(s)
tanneurs.csv :
  rejetée : tanneurs.csv:4 : date «  » illisible
  4 lignes lues, 1 rejetée(s)
lardenne.csv :
  rejetée : lardenne.csv:5 : date « 2026-11-31T09:00:00 » illisible
  4 lignes lues, 1 rejetée(s)
9 emprunts écrits, 2 doublon(s) retiré(s), 3 ligne(s) rejetée(s)
```

Et les codes de sortie que l'outil rend :

| Situation | Code |
|---|---|
| tout est lu, aucune ligne rejetée | **0** |
| le JSON est écrit, mais des lignes ont été rejetées | **2** |
| la commande est fausse, ou un fichier est illisible (étapes 01 et 02) | **1** |

Un code à part pour « écrit, mais incomplet » laisse le choix à celui qui enchaîne : un script peut accepter 2 en le signalant, ou refuser. Les codes au-delà de 1 n'ont pas de sens fixé : l'outil les choisit et les documente.

🚧 **À écrire** : dans `import.mjs`, le nom de chaque fichier avant sa lecture, la ligne `N lignes lues, N rejetée(s)` après, puis, après le tri, la ligne de bilan, qui compte les doublons comme la différence entre le nombre d'emprunts avant et après `dedupe`. Le JSON reste écrit avant le bilan ; terminez avec **`process.exit`** et le code du tableau.

📖 [`process.exit` et `process.exitCode`](https://nodejs.org/api/process.html#processexitcode) · [Les codes de sortie que Node utilise lui-même](https://nodejs.org/api/process.html#exit-codes)

```hint
Ajoutez à chaque `report` son total dans une variable `rejected`, déclarée avant la boucle sur les fichiers. Gardez `loans.length` dans une variable `before` juste avant `dedupe`. La dernière ligne : `process.exit(rejected > 0 ? 2 : 0);`.
```

Le contrôle lance l'outil sur les trois exports, puis sur un petit export propre qu'il crée dans `/tmp`, et compare les codes et la ligne de bilan.

```verify
cd ~/byte-layers/node/csv-import 2>/dev/null && [ -f import.mjs ] || { echo "Il n'y a pas de import.mjs dans ~/byte-layers/node/csv-import : commencez par l'étape 01."; exit 1; }
node import.mjs data/centre.csv data/tanneurs.csv data/lardenne.csv > /tmp/csv-import-loans.json 2> /tmp/csv-import-err.txt; code=$?
[ $code -eq 2 ] || { echo "Sur les trois exports, 3 lignes sont rejetées : attendu le code 2, trouvé $code."; exit 1; }
last=$(tail -1 /tmp/csv-import-err.txt)
printf '%s' "$last" | grep -q "9 emprunts" && printf '%s' "$last" | grep -q "2 doublon" && printf '%s' "$last" | grep -q "3 ligne" || { echo "La dernière ligne de stderr doit donner 9 emprunts, 2 doublons et 3 lignes rejetées ; trouvé : $last"; exit 1; }
grep -q "^tanneurs.csv" /tmp/csv-import-err.txt && grep -q "4 lignes lues, 1 rejet" /tmp/csv-import-err.txt || { echo "Chaque fichier doit avoir son rapport : son nom, puis « N lignes lues, N rejetée(s) »."; exit 1; }
node -e 'const l = JSON.parse(require("fs").readFileSync("/tmp/csv-import-loans.json", "utf8")); if (l.length !== 9) { console.log(`Le JSON doit toujours contenir 9 emprunts, trouvé ${l.length}.`); process.exit(1); }' || { echo "La sortie standard doit rester un JSON seul : le rapport va sur stderr."; exit 1; }
printf 'titre,auteur,date_emprunt,carte\nDune,Frank Herbert,2026-11-03,C-1042\n' > /tmp/csv-import-propre.csv
node import.mjs /tmp/csv-import-propre.csv > /dev/null 2>&1; code=$?
[ $code -eq 0 ] || { echo "Sur un export sans ligne rejetée : attendu le code 0, trouvé $code."; exit 1; }
echo "Le rapport est sur stderr, et le code dit s'il manque des lignes : 2 ici, 0 sur un export propre."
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
let rejected = 0;
for (const path of positionals) {
  const report = { read: 0, rejected: 0 };
  console.error(`${basename(path)} :`);
  for (const row of readCsv(path, report)) {
    const loanedOn = normalizeDate(row.loanedOn);
    if (!loanedOn) {
      reject(report, `${row.library}.csv:${row.line} : date « ${row.loanedOn} » illisible`);
      continue;
    }
    const { library, card, title, author } = row;
    loans.push({ library, card, title, author, loanedOn });
  }
  console.error(`  ${report.read} lignes lues, ${report.rejected} rejetée(s)`);
  rejected += report.rejected;
}

const before = loans.length;
loans = dedupe(loans);
const key = values.sort === "title" ? "title" : "loanedOn";
loans.sort((a, b) => a[key].localeCompare(b[key], "fr") || a.title.localeCompare(b.title, "fr"));

console.log(JSON.stringify(loans, null, 2));
console.error(`${loans.length} emprunts écrits, ${before - loans.length} doublon(s) retiré(s), ${rejected} ligne(s) rejetée(s)`);
process.exit(rejected > 0 ? 2 : 0);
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
let rejected = 0;
for (const path of positionals) {
  const report = { read: 0, rejected: 0 };
  console.error(`${basename(path)} :`);
  for (const row of readCsv(path, report)) {
    const loanedOn = normalizeDate(row.loanedOn);
    if (!loanedOn) {
      reject(report, `${row.library}.csv:${row.line} : date « ${row.loanedOn} » illisible`);
      continue;
    }
    const { library, card, title, author } = row;
    loans.push({ library, card, title, author, loanedOn });
  }
  console.error(`  ${report.read} lignes lues, ${report.rejected} rejetée(s)`);
  rejected += report.rejected;
}

const before = loans.length;
loans = dedupe(loans);
const key = values.sort === "title" ? "title" : "loanedOn";
loans.sort((a, b) => a[key].localeCompare(b[key], "fr") || a.title.localeCompare(b.title, "fr"));

console.log(JSON.stringify(loans, null, 2));
console.error(`${loans.length} emprunts écrits, ${before - loans.length} doublon(s) retiré(s), ${rejected} ligne(s) rejetée(s)`);
process.exit(rejected > 0 ? 2 : 0);
EOF
```
````

## 04.2 - Le script qui enchaîne s'arrête sur le code 2

<!-- goal: run, observe -->

Voici l'usage pour lequel l'outil est fait : préparer `loans.json`, puis, seulement si tout s'est bien passé, le passer à l'étape suivante. Ici, l'étape suivante est un simple `echo` ; dans la vraie vie, ce serait l'import dans le nouveau logiciel. `&&` ne lance la commande de droite que si celle de gauche a rendu 0.

```exec
cd ~/byte-layers/node/csv-import && node import.mjs data/*.csv > loans.json && echo "import lancé"; echo "code de sortie : $?"
```

Le rapport s'affiche, mais pas `import lancé` :

```text
centre.csv :
  rejetée : centre.csv:4 : 5 champs au lieu de 4
  6 lignes lues, 1 rejetée(s)
…
9 emprunts écrits, 2 doublon(s) retiré(s), 3 ligne(s) rejetée(s)
code de sortie : 2
```

`loans.json` est pourtant bien écrit, avec ses 9 emprunts : c'est le choix du code 2, le fichier existe, mais personne ne l'importe sans avoir regardé les trois lignes rejetées. Un `try … catch` qui aurait affiché le rapport sans choisir de code aurait rendu 0, et l'import serait parti avec trois emprunts en moins.

> ⚖️ **Limite.** L'outil rejette à juste titre le titre qui contient une virgule, mais un vrai export contient tôt ou tard des guillemets, des guillemets doublés ou un retour à la ligne dans un champ. Les gérer à la main, c'est écrire un lecteur de CSV complet. Le lab [Le même outil avec commander et csv-parse](https://byte-layers.com/fr/labs/csv-import-cli-libs) reprend cet outil avec des bibliothèques, et la ligne 4 du Centre y passe.

## Récap

- Un outil en ligne de commande reçoit ses **arguments** dans `process.argv` ; **`util.parseArgs`** sépare les **options** des **arguments positionnels** et lève une erreur sur une option inconnue, qu'un **`try … catch`** transforme en message court.
- Le résultat va sur la **sortie standard**, avec `console.log` ; l'aide demandée aussi. Les erreurs et le **rapport** vont sur la **sortie d'erreur**, avec `console.error`, et ne se mélangent jamais au JSON.
- Un CSV réel demande de retirer le **BOM**, d'accepter les fins de ligne `\r\n`, de deviner le **séparateur** et de traduire les noms de colonnes ; `split` ne connaît pas les **guillemets**.
- Une date se **normalise** en vérifiant qu'elle existe, parce que `Date.UTC` accepte le 31 novembre sans rien dire ; les **doublons** se retirent avec une clé et un `Set` ; `localeCompare(…, "fr")` trie comme un dictionnaire.
- Le **code de sortie** est ce que lit le script qui enchaîne : 0 si tout va bien, 1 pour une erreur d'usage, 2 ici pour « écrit, mais incomplet ».

Pour la même fusion avec des bibliothèques npm, et voir ce qu'elles changent : [Le même outil avec commander et csv-parse](https://byte-layers.com/fr/labs/csv-import-cli-libs).

## Nettoyage

Ce bloc supprime le dossier du lab, l'outil et les exports compris, ainsi que les fichiers que les contrôles ont écrits dans `/tmp`.

```exec
rm -rf ~/byte-layers/node/csv-import /tmp/csv-import-*.json /tmp/csv-import-*.txt /tmp/csv-import-propre.csv
```
