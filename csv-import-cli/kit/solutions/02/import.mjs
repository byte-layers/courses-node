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
