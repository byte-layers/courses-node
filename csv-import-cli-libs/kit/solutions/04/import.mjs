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
