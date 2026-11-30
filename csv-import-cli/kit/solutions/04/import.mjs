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
