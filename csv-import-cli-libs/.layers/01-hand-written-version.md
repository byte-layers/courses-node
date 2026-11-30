---
title: "01 - Les exports et la version à la main"
description: "Créer le dossier du lab, les trois exports CSV et les deux fichiers de la version écrite avec Node seul, la lancer, puis repérer les deux morceaux que les bibliothèques vont remplacer."
---

Pour comparer, il faut deux versions qui font le même travail. Cette étape installe la première, écrite avec Node seul, et ses données ; vous la lancez, puis vous repérez ce que la seconde changera.

## 01.1 - Créer le dossier du lab et les trois exports

Cette section est un **support** : vous pouvez créer les fichiers avec le bouton ▶ de chaque bloc sans tout lire. Le premier bloc crée le dossier du lab et son sous-dossier `data/`.

```exec
mkdir -p ~/byte-layers/node/csv-import-libs/data
```

La médiathèque du Centre exporte avec des virgules. Sa ligne 4 contient un titre entre guillemets, parce qu'il contient lui-même une virgule, et sa dernière ligne répète la première.

```exec
cat > ~/byte-layers/node/csv-import-libs/data/centre.csv <<'EOF'
titre,auteur,date_emprunt,carte
Dune,Frank Herbert,2026-11-03,C-1042
Fondation,Isaac Asimov,2026-11-04,C-1187
"Le Seigneur des anneaux, tome 1",J. R. R. Tolkien,2026-11-04,C-1042
Les Fourmis,Bernard Werber,2026-11-05,C-0931
L'Étranger,Albert Camus,2026-11-06,C-1187
Dune,Frank Herbert,2026-11-03,C-1042
EOF
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cat > …/centre.csv` | `cat` recopie ce qu'il reçoit ; `>` envoie le résultat dans le fichier, créé ou remplacé |
> | `<<'EOF'` … `EOF` | un *heredoc* : les lignes jusqu'à `EOF` sont données à `cat` ; les guillemets autour de `EOF` empêchent le shell de toucher à leur contenu |

La bibliothèque des Tanneurs exporte depuis un tableur : points-virgules, dates `JJ/MM/AAAA`, fins de ligne Windows (`\r\n`), un **BOM** en tête (trois octets invisibles qu'Excel ajoute au début d'un fichier UTF-8), une ligne vide à la fin et un emprunt sans date. `printf` écrit ces caractères invisibles à partir de leurs codes.

```exec
printf '\xef\xbb\xbfTitre;Auteur;Date;N\xc2\xb0 carte\r\nLe Nom du vent;Patrick Rothfuss;02/11/2026;T-0457\r\nDune ;Frank Herbert;07/11/2026;T-0102\r\nChroniques martiennes;Ray Bradbury;;T-0457\r\nFondation;Isaac Asimov;8/11/2026;T-0233\r\n\r\n' > ~/byte-layers/node/csv-import-libs/data/tanneurs.csv
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `\xef\xbb\xbf` | les trois octets du BOM |
> | `N\xc2\xb0 carte` | `N° carte` : `\xc2\xb0` sont les deux octets du signe `°` en UTF-8 |
> | `\r\n` | une fin de ligne Windows |

La bibliothèque de Lardenne met la carte en première colonne, date chaque emprunt à la seconde près, écrit *Hypérion* deux fois, une fois sans majuscule, et date un emprunt du 31 novembre.

```exec
cat > ~/byte-layers/node/csv-import-libs/data/lardenne.csv <<'EOF'
carte,titre,auteur,emprunte_le
L-0078,Hypérion,Dan Simmons,2026-11-01T10:24:00
L-0078,hypérion,Dan Simmons,2026-11-01T10:24:00
L-0112,La Horde du Contrevent,Alain Damasio,2026-11-09T16:02:00
L-0112,Les Fourmis,Bernard Werber,2026-11-31T09:00:00
EOF
```

## 01.2 - Créer la version à la main

La version à la main tient en deux fichiers. **`loans.mjs`** contient ce qui ne dépend pas de la lecture du CSV : la table des noms de colonnes, la normalisation des dates, la transformation d'une ligne en emprunt, les doublons et le tri. Les deux versions l'importeront telles quelles : la comparaison ne porte que sur ce qui change.

```exec
cat > ~/byte-layers/node/csv-import-libs/loans.mjs <<'EOF'
// loans.mjs : ce qui ne dépend pas de la lecture du CSV, partagé par les deux versions

// Les noms de colonnes de chaque bibliothèque, vers ceux du JSON
export const COLUMNS = {
  "titre": "title",
  "auteur": "author",
  "date_emprunt": "loanedOn",
  "date": "loanedOn",
  "emprunte_le": "loanedOn",
  "carte": "card",
  "n° carte": "card",
};

// 2026-11-03, 2026-11-01T10:24:00 ou 8/11/2026 : rend 2026-11-08, ou null
export function normalizeDate(value) {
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

// Une ligne lue ({ library, line, title, author, loanedOn, card }) : l'emprunt, ou un message
export function toLoan(row) {
  const loanedOn = normalizeDate(row.loanedOn ?? "");
  if (!loanedOn) return { error: `${row.library}.csv:${row.line} : date « ${row.loanedOn} » illisible` };
  const { library, card, title, author } = row;
  return { loan: { library, card, title, author, loanedOn } };
}

export function dedupe(loans) {
  const seen = new Set();
  return loans.filter((loan) => {
    const key = `${loan.card}|${loan.title.toLowerCase()}|${loan.loanedOn}`;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

export function sortLoans(loans, field) {
  const key = field === "title" ? "title" : "loanedOn";
  return loans.sort((a, b) => a[key].localeCompare(b[key], "fr") || a.title.localeCompare(b.title, "fr"));
}
EOF
```

**`import-main.mjs`** est l'outil lui-même : les arguments avec `util.parseArgs`, la lecture des CSV avec `split`, la boucle sur les fichiers, le rapport sur la sortie d'erreur et le code de sortie.

```exec
cat > ~/byte-layers/node/csv-import-libs/import-main.mjs <<'EOF'
// import-main.mjs : la version à la main, sans dépendance (référence)
import { parseArgs } from "node:util";
import { readFileSync } from "node:fs";
import { basename } from "node:path";
import { COLUMNS, toLoan, dedupe, sortLoans } from "./loans.mjs";

const USAGE = `Usage : node import-main.mjs [options] <fichier.csv>...

Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.

Options :
  --sort <champ>  tri des emprunts : date (par défaut) ou title
  -h, --help      affiche cette aide`;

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

// Lecture à la main : BOM, fins de ligne, séparateur, nombre de champs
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

let loans = [];
let rejected = 0;
for (const path of positionals) {
  const report = { read: 0, rejected: 0 };
  console.error(`${basename(path)} :`);
  for (const row of readCsv(path, report)) {
    const { loan, error } = toLoan(row);
    if (error) reject(report, error);
    else loans.push(loan);
  }
  console.error(`  ${report.read} lignes lues, ${report.rejected} rejetée(s)`);
  rejected += report.rejected;
}

const before = loans.length;
loans = sortLoans(dedupe(loans), values.sort);
console.log(JSON.stringify(loans, null, 2));
console.error(`${loans.length} emprunts écrits, ${before - loans.length} doublon(s) retiré(s), ${rejected} ligne(s) rejetée(s)`);
process.exit(rejected > 0 ? 2 : 0);
EOF
```

## 01.3 - Lancer la version à la main et repérer ce qui va changer

Lancez la version à la main sur les trois exports, le JSON envoyé dans `ref.json` ; `echo $?` affiche ensuite le code de sortie, et le `;` le lance même quand l'outil sort en erreur.

```exec
cd ~/byte-layers/node/csv-import-libs && node import-main.mjs data/*.csv > ref.json; echo "code de sortie : $?"
```

Le rapport s'affiche sur la sortie d'erreur :

```text
centre.csv :
  rejetée : centre.csv:4 : 5 champs au lieu de 4
  6 lignes lues, 1 rejetée(s)
lardenne.csv :
  rejetée : lardenne.csv:5 : date « 2026-11-31T09:00:00 » illisible
  4 lignes lues, 1 rejetée(s)
tanneurs.csv :
  rejetée : tanneurs.csv:4 : date «  » illisible
  4 lignes lues, 1 rejetée(s)
9 emprunts écrits, 2 doublon(s) retiré(s), 3 ligne(s) rejetée(s)
code de sortie : 2
```

Le code 2 veut dire, pour cet outil, « JSON écrit, mais des lignes ont été rejetées ». Deux rejets sont justes : un emprunt sans date, une date qui n'existe pas. Le troisième est un défaut de l'outil : `split(",")` coupe `"Le Seigneur des anneaux, tome 1"` à sa virgule, parce qu'il ne connaît pas les guillemets du format CSV.

Ouvrez `import-main.mjs` dans votre éditeur. Deux morceaux sont du travail que des bibliothèques savent faire, et ce sont ceux que vous allez remplacer :

| Morceau de `import-main.mjs` | Remplacé par | À l'étape |
|---|---|---|
| `USAGE`, `readArgs` et les trois `if` qui vérifient les arguments, environ 35 lignes | **commander** | 03 |
| `readCsv` : BOM, fins de ligne, séparateur, nombre de champs, environ 30 lignes | **csv-parse** | 04 |
| la boucle sur les fichiers, le rapport, le code de sortie | rien : vous les reprenez | 04 |
| `loans.mjs` : dates, doublons, tri | rien : importé tel quel | - |
