---
title: "02 - Lire trois exports qui ne se ressemblent pas"
description: "Écrire readCsv : lire le fichier, retirer le BOM, couper les lignes Windows et Unix, deviner le séparateur, traduire les noms de colonnes de chaque bibliothèque, rejeter une ligne qui n'a pas le bon nombre de champs, et écrire les lignes lues en JSON."
---

L'outil sait ce qu'on lui demande ; il doit maintenant lire les fichiers. Les trois exports racontent la même chose, des emprunts, mais chacun à sa façon : séparateur, noms et ordre des colonnes, fins de ligne, BOM. Cette étape les ramène tous à une même forme, une ligne du fichier devenant un objet aux clés `title`, `author`, `loanedOn` et `card`.

## 02.1 - Lire un fichier et le découper en lignes

<!-- goal: implement -->

Une fonction **`readCsv(path, report)`** lit un fichier et rend ses lignes sous forme d'objets. Voici ce qu'elle doit faire, dans l'ordre :

| Geste | Pourquoi |
|---|---|
| lire le fichier avec `readFileSync(path, "utf8")` ; s'il est illisible, un message sur stderr et le code 1 | un fichier absent ne doit pas afficher une pile d'appels |
| retirer le **BOM**, le caractère `﻿`, s'il ouvre le texte | sinon il colle au premier nom de colonne, `﻿Titre` |
| couper le texte avec `split(/\r?\n/)` | l'expression accepte les fins de ligne Windows (`\r\n`) et Unix (`\n`) |
| choisir le séparateur : `;` si la ligne d'en-tête en contient un, `,` sinon | les Tanneurs exportent avec des points-virgules |
| traduire chaque nom de colonne avec la table `COLUMNS`, après `trim()` et `toLowerCase()` | `Titre`, `titre` et ` titre ` deviennent `title` |
| ignorer les lignes vides ; pour les autres, `report.read++` | l'export des Tanneurs finit par une ligne vide |
| une ligne qui n'a pas autant de champs que l'en-tête est **rejetée**, avec un message sur stderr | `"Le Seigneur des anneaux, tome 1"` contient une virgule |
| sinon, un objet `{ library, line, title, author, loanedOn, card }`, chaque valeur passée par `trim()` | `library` est le nom du fichier sans `.csv`, `line` le numéro de la ligne dans le fichier |

La table des noms de colonnes est donnée : ajoutez-la sous `USAGE`, avec la fonction `reject`, qui compte une ligne rejetée et l'annonce sur stderr.

```javascript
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

function reject(report, message) {
  report.rejected++;
  console.error(`  rejetée : ${message}`);
}
```

🚧 **À écrire** : dans `import.mjs`, la fonction `readCsv(path, report)` du tableau, avec `readFileSync` (à importer de `node:fs`) et `basename` (de `node:path`) pour le nom de la bibliothèque. Puis remplacez la ligne provisoire `Fichiers à lire` par une boucle sur `positionals` : pour chaque fichier, un `report` neuf, `{ read: 0, rejected: 0 }`, et les lignes rendues par `readCsv` ajoutées à un tableau `rows`. À la fin, écrivez `rows` sur stdout avec `console.log(JSON.stringify(rows, null, 2))`.

📖 [`fs.readFileSync`](https://nodejs.org/api/fs.html#fsreadfilesyncpath-options) · [`path.basename` et son second argument](https://nodejs.org/api/path.html#pathbasenamepath-suffix) · [`String.prototype.split` avec une expression régulière (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/String/split)

```hint
L'en-tête traduit : `const header = lines[0].split(separator).map((name) => COLUMNS[name.trim().toLowerCase()]);`. Pour une ligne : `const fields = lines[i].split(separator);`, puis, si les longueurs concordent, `header.forEach((key, k) => { row[key] = fields[k].trim(); });`. La ligne `i` du tableau est la ligne `i + 1` du fichier.
```

Le contrôle lance l'outil sur les trois exports et lit le JSON obtenu : 13 lignes gardées, celles des Tanneurs avec les bonnes clés, et la ligne 4 du Centre annoncée comme rejetée.

```verify
cd ~/byte-layers/node/csv-import 2>/dev/null && [ -f import.mjs ] || { echo "Il n'y a pas de import.mjs dans ~/byte-layers/node/csv-import : commencez par l'étape 01."; exit 1; }
node import.mjs data/centre.csv data/tanneurs.csv data/lardenne.csv > /tmp/csv-import-rows.json 2> /tmp/csv-import-err.txt; code=$?
[ $code -eq 0 ] || { echo "L'outil sort avec le code $code sur les trois exports. Sa sortie d'erreur :"; head -5 /tmp/csv-import-err.txt; exit 1; }
[ -s /tmp/csv-import-rows.json ] || { echo "Rien sur la sortie standard : écrivez rows avec console.log(JSON.stringify(rows, null, 2))."; exit 1; }
node -e '
const rows = JSON.parse(require("fs").readFileSync("/tmp/csv-import-rows.json", "utf8"));
if (!Array.isArray(rows)) { console.log("La sortie standard doit être un tableau JSON."); process.exit(1); }
if (rows.length !== 13) { console.log(`Attendu 13 lignes gardées (5 + 4 + 4), trouvé ${rows.length}. Les lignes vides sont-elles ignorées ?`); process.exit(1); }
const t = rows.find((r) => r.library === "tanneurs");
if (!t) { console.log("Aucune ligne n a library: \"tanneurs\" : library est le nom du fichier sans .csv."); process.exit(1); }
if (t.title !== "Le Nom du vent" || t.card !== "T-0457" || t.loanedOn !== "02/11/2026") { console.log("Première ligne des Tanneurs : attendu title \"Le Nom du vent\", card \"T-0457\", loanedOn \"02/11/2026\", trouvé " + JSON.stringify(t)); process.exit(1); }
if (rows.some((r) => r.title === "Dune ")) { console.log("Un titre garde son espace final (\"Dune \") : passez chaque valeur par trim()."); process.exit(1); }
const l = rows.find((r) => r.library === "lardenne");
if (!l || l.card !== "L-0078" || l.title !== "Hypérion") { console.log("Première ligne de Lardenne : attendu card \"L-0078\" et title \"Hypérion\", trouvé " + JSON.stringify(l)); process.exit(1); }
' || exit 1
grep -q "centre.csv:4" /tmp/csv-import-err.txt || { echo "La ligne 4 du Centre (le titre avec une virgule) doit être annoncée sur stderr, avec centre.csv:4."; exit 1; }
echo "Les trois exports sont lus : 13 lignes, une rejetée, les mêmes clés partout."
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

const rows = [];
for (const path of positionals) {
  const report = { read: 0, rejected: 0 };
  rows.push(...readCsv(path, report));
}
console.log(JSON.stringify(rows, null, 2));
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

const rows = [];
for (const path of positionals) {
  const report = { read: 0, rejected: 0 };
  rows.push(...readCsv(path, report));
}
console.log(JSON.stringify(rows, null, 2));
EOF
```
````

Lancez l'outil sur les trois exports, en envoyant le JSON dans un fichier : la sortie d'erreur, elle, reste à l'écran.

```exec
cd ~/byte-layers/node/csv-import && node import.mjs data/centre.csv data/tanneurs.csv data/lardenne.csv > rows.json && head -17 rows.json
```

Seule la ligne rejetée s'affiche avant les premières lignes du JSON :

```text
  rejetée : centre.csv:4 : 5 champs au lieu de 4
[
  {
    "library": "centre",
    "line": 2,
    "title": "Dune",
    "author": "Frank Herbert",
    "loanedOn": "2026-11-03",
    "card": "C-1042"
  },
  {
    "library": "centre",
    "line": 3,
    "title": "Fondation",
    "author": "Isaac Asimov",
    "loanedOn": "2026-11-04",
    "card": "C-1187"
  },
```

## 02.2 - La ligne rejetée : la limite de `split`

<!-- goal: observe -->

La ligne 4 du Centre est un emprunt valable, *Le Seigneur des anneaux, tome 1*. Le format CSV met entre guillemets un champ qui contient le séparateur ; `split(",")` ne connaît pas les guillemets et coupe au milieu du titre :

```text
"Le Seigneur des anneaux, tome 1",J. R. R. Tolkien,2026-11-04,C-1042
```

`split` en tire cinq morceaux : `"Le Seigneur des anneaux`, ` tome 1"`, `J. R. R. Tolkien`, `2026-11-04` et `C-1042`. Rejeter la ligne en le disant vaut mieux que l'importer de travers : un titre coupé et un auteur à la place de la date. Lire correctement les guillemets demande un vrai lecteur de CSV ; c'est ce que fait la bibliothèque csv-parse, dans le lab [Le même outil avec commander et csv-parse](https://byte-layers.com/fr/labs/csv-import-cli-libs). Ici, la ligne reste rejetée, et le rapport de l'étape 04 la comptera.
