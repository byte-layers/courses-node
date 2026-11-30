---
title: "04 - La lecture des CSV avec csv-parse"
description: "Remplacer le readCsv écrit à la main par csv-parse : BOM, deux séparateurs, noms de colonnes traduits, valeurs nettoyées, lignes vides ignorées, numéros de ligne gardés ; puis reprendre la boucle, le rapport et le code de sortie de la version à la main, et voir la ligne 4 du Centre passer."
---

Le `readCsv` de la version à la main retire le BOM, coupe les lignes, devine le séparateur et compte les champs, mais il ne connaît pas les guillemets. csv-parse lit le format CSV en entier ; il reste à lui dire à quoi ressemblent ces trois exports.

## 04.1 - Lire les trois exports avec `parse`

<!-- goal: implement -->

csv-parse propose une fonction **`parse(texte, options)`**, à importer de `csv-parse/sync` : elle lit tout le texte d'un coup et rend un tableau d'**enregistrements**. Chaque geste de l'ancien `readCsv` correspond à une option ; à vous de trouver sa valeur dans la documentation :

| Geste de `readCsv` à la main | Option de `parse` |
|---|---|
| retirer le BOM | `bom` |
| deviner le séparateur, `,` ou `;` | `delimiter`, qui accepte plusieurs séparateurs |
| traduire l'en-tête avec `COLUMNS` | `columns`, qui accepte aussi une fonction |
| `trim()` sur chaque valeur | `trim` |
| ignorer les lignes vides | `skip_empty_lines` |
| garder le numéro de ligne pour le rapport | `info`, qui change la forme de chaque enregistrement rendu |
| les fins de ligne `\r\n` et les guillemets | rien : c'est le format CSV, csv-parse le suit |

🚧 **À écrire** : dans `import.mjs`, à la place de la ligne provisoire de l'étape 03, une fonction `readCsv(path, report)` qui lit le fichier avec `readFileSync`, le passe à **`parse`** avec les options du tableau, ajoute le nombre d'enregistrements à `report.read`, et rend pour chacun un objet `{ library, line, ...record }`, comme l'ancien. Un fichier illisible ou un CSV mal formé est signalé avec **`program.error(message)`**, qui écrit le message sur stderr et sort avec le code 1. Reprenez ensuite, de `import-main.mjs`, la boucle sur les fichiers, le rapport, le tri et le code de sortie, en important `COLUMNS`, `toLoan`, `dedupe` et `sortLoans` de `./loans.mjs`.

📖 [csv-parse : l'API `csv-parse/sync`](https://csv.js.org/parse/api/sync/) · [csv-parse : les options `bom`, `columns`, `delimiter`, `info`, `skip_empty_lines`, `trim`](https://csv.js.org/parse/options/) · [commander : `program.error`](https://github.com/tj/commander.js#display-error)

```hint
`parse(readFileSync(path, "utf8"), { bom: true, delimiter: [",", ";"], columns: (header) => header.map((name) => COLUMNS[name.trim().toLowerCase()]), skip_empty_lines: true, trim: true, info: true })`. Avec `info: true`, chaque élément rendu se décompose ainsi : `records.map(({ record, info }) => ({ library, line: info.lines, ...record }))`.
```

Le contrôle lance votre outil sur les trois exports et compare son JSON à celui de la version à la main.

```verify
cd ~/byte-layers/node/csv-import-libs 2>/dev/null && [ -d node_modules/csv-parse ] || { echo "csv-parse n'est pas installé dans ~/byte-layers/node/csv-import-libs : faites l'étape 02."; exit 1; }
[ -f import.mjs ] && grep -q "csv-parse" import.mjs || { echo "import.mjs doit importer parse de csv-parse/sync."; exit 1; }
node import.mjs data/centre.csv data/tanneurs.csv data/lardenne.csv > /tmp/csv-libs-loans.json 2> /tmp/csv-libs-err.txt; code=$?
[ $code -eq 2 ] || { echo "Sur les trois exports, 2 lignes restent rejetées (les deux dates) : attendu le code 2, trouvé $code. Sortie d'erreur :"; head -5 /tmp/csv-libs-err.txt; exit 1; }
[ -s /tmp/csv-libs-loans.json ] || { echo "Rien sur la sortie standard : écrivez les emprunts avec console.log(JSON.stringify(loans, null, 2))."; exit 1; }
node -e '
const loans = JSON.parse(require("fs").readFileSync("/tmp/csv-libs-loans.json", "utf8"));
const fail = (m) => { console.log(m); process.exit(1); };
if (loans.length !== 10) fail(`Attendu 10 emprunts (les 9 de la version à la main et Le Seigneur des anneaux), trouvé ${loans.length}.`);
const lotr = loans.find((l) => l.title === "Le Seigneur des anneaux, tome 1");
if (!lotr || lotr.author !== "J. R. R. Tolkien" || lotr.loanedOn !== "2026-11-04") fail("La ligne 4 du Centre doit donner title \"Le Seigneur des anneaux, tome 1\", author \"J. R. R. Tolkien\", loanedOn \"2026-11-04\" ; trouvé " + JSON.stringify(lotr));
const t = loans.find((l) => l.card === "T-0457");
if (!t || t.title !== "Le Nom du vent" || t.loanedOn !== "2026-11-02") fail("Le premier emprunt des Tanneurs doit être lu (BOM, ; et dates JJ/MM/AAAA) : trouvé " + JSON.stringify(t));
if (loans.some((l) => l.title === "Dune ")) fail("Un titre garde son espace final : trim: true.");
' || exit 1
grep -q "tanneurs.csv:4" /tmp/csv-libs-err.txt && grep -q "lardenne.csv:5" /tmp/csv-libs-err.txt || { echo "Les rejets doivent donner le bon numéro de ligne (tanneurs.csv:4, lardenne.csv:5) : utilisez info: true et info.lines."; exit 1; }
tail -1 /tmp/csv-libs-err.txt | grep -q "10 emprunts" || { echo "La dernière ligne de stderr doit être le bilan, avec 10 emprunts."; exit 1; }
echo "csv-parse lit les trois exports : 10 emprunts, Le Seigneur des anneaux compris."
```

````solution
`import.mjs` :

```javascript
// import.mjs : la même fusion, avec commander et csv-parse
import { readFileSync } from "node:fs";
import { basename } from "node:path";
import { Command, Option } from "commander";
import { parse } from "csv-parse/sync";
import { COLUMNS, toLoan, dedupe, sortLoans } from "./loans.mjs";

const program = new Command()
  .name("import")
  .description("Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.")
  .argument("<fichiers...>", "les exports CSV à fusionner")
  .addOption(new Option("--sort <champ>", "tri des emprunts").choices(["date", "title"]).default("date"))
  .parse();

const files = program.args;
const { sort } = program.opts();

// Lecture par csv-parse : BOM, guillemets, fins de ligne et séparateurs
function readCsv(path, report) {
  const library = basename(path, ".csv");
  let records;
  try {
    records = parse(readFileSync(path, "utf8"), {
      bom: true,
      delimiter: [",", ";"],
      columns: (header) => header.map((name) => COLUMNS[name.trim().toLowerCase()]),
      skip_empty_lines: true,
      trim: true,
      info: true,
    });
  } catch (error) {
    program.error(`impossible de lire ${path} : ${error.message}`);
  }
  report.read += records.length;
  return records.map(({ record, info }) => ({ library, line: info.lines, ...record }));
}

let loans = [];
let rejected = 0;
for (const path of files) {
  const report = { read: 0, rejected: 0 };
  console.error(`${basename(path)} :`);
  for (const row of readCsv(path, report)) {
    const { loan, error } = toLoan(row);
    if (error) {
      report.rejected++;
      console.error(`  rejetée : ${error}`);
    } else {
      loans.push(loan);
    }
  }
  console.error(`  ${report.read} lignes lues, ${report.rejected} rejetée(s)`);
  rejected += report.rejected;
}

const before = loans.length;
loans = sortLoans(dedupe(loans), sort);
console.log(JSON.stringify(loans, null, 2));
console.error(`${loans.length} emprunts écrits, ${before - loans.length} doublon(s) retiré(s), ${rejected} ligne(s) rejetée(s)`);
process.exit(rejected > 0 ? 2 : 0);
```

Pour écrire ce fichier d'un coup depuis le terminal, ce bloc le remplace par la solution :

```bash
cat > ~/byte-layers/node/csv-import-libs/import.mjs <<'EOF'
// import.mjs : la même fusion, avec commander et csv-parse
import { readFileSync } from "node:fs";
import { basename } from "node:path";
import { Command, Option } from "commander";
import { parse } from "csv-parse/sync";
import { COLUMNS, toLoan, dedupe, sortLoans } from "./loans.mjs";

const program = new Command()
  .name("import")
  .description("Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.")
  .argument("<fichiers...>", "les exports CSV à fusionner")
  .addOption(new Option("--sort <champ>", "tri des emprunts").choices(["date", "title"]).default("date"))
  .parse();

const files = program.args;
const { sort } = program.opts();

// Lecture par csv-parse : BOM, guillemets, fins de ligne et séparateurs
function readCsv(path, report) {
  const library = basename(path, ".csv");
  let records;
  try {
    records = parse(readFileSync(path, "utf8"), {
      bom: true,
      delimiter: [",", ";"],
      columns: (header) => header.map((name) => COLUMNS[name.trim().toLowerCase()]),
      skip_empty_lines: true,
      trim: true,
      info: true,
    });
  } catch (error) {
    program.error(`impossible de lire ${path} : ${error.message}`);
  }
  report.read += records.length;
  return records.map(({ record, info }) => ({ library, line: info.lines, ...record }));
}

let loans = [];
let rejected = 0;
for (const path of files) {
  const report = { read: 0, rejected: 0 };
  console.error(`${basename(path)} :`);
  for (const row of readCsv(path, report)) {
    const { loan, error } = toLoan(row);
    if (error) {
      report.rejected++;
      console.error(`  rejetée : ${error}`);
    } else {
      loans.push(loan);
    }
  }
  console.error(`  ${report.read} lignes lues, ${report.rejected} rejetée(s)`);
  rejected += report.rejected;
}

const before = loans.length;
loans = sortLoans(dedupe(loans), sort);
console.log(JSON.stringify(loans, null, 2));
console.error(`${loans.length} emprunts écrits, ${before - loans.length} doublon(s) retiré(s), ${rejected} ligne(s) rejetée(s)`);
process.exit(rejected > 0 ? 2 : 0);
EOF
```
````

## 04.2 - Lancer la nouvelle version

<!-- goal: run, observe -->

Lancez votre version sur les trois exports, comme la version à la main à l'étape 01.

```exec
cd ~/byte-layers/node/csv-import-libs && node import.mjs data/*.csv > loans.json; echo "code de sortie : $?"
```

Le rapport a changé pour le Centre et dans le bilan :

```text
centre.csv :
  6 lignes lues, 0 rejetée(s)
lardenne.csv :
  rejetée : lardenne.csv:5 : date « 2026-11-31T09:00:00 » illisible
  4 lignes lues, 1 rejetée(s)
tanneurs.csv :
  rejetée : tanneurs.csv:4 : date «  » illisible
  4 lignes lues, 1 rejetée(s)
10 emprunts écrits, 2 doublon(s) retiré(s), 2 ligne(s) rejetée(s)
code de sortie : 2
```

La ligne 4 du Centre est lue : csv-parse a reconnu les guillemets, et le titre garde sa virgule. Les deux dates restent rejetées, et le code reste 2 : ces rejets viennent de `loans.mjs`, que les deux versions partagent, et ils sont justes.

csv-parse rejette aussi ce que `split` laissait passer. Un champ dont les guillemets ne sont jamais fermés arrête la lecture avec un message précis, que `program.error` affiche avec le code 1 :

```exec
cd ~/byte-layers/node/csv-import-libs && printf 'titre,auteur\n"Dune,Frank Herbert\n' > /tmp/csv-libs-casse.csv && node import.mjs /tmp/csv-libs-casse.csv; echo "code de sortie : $?"
```

Le terminal affiche le nom du fichier, puis le message de csv-parse :

```text
csv-libs-casse.csv :
impossible de lire /tmp/csv-libs-casse.csv : Quote Not Closed: the parsing is finished with an opening quote at line 2
code de sortie : 1
```
