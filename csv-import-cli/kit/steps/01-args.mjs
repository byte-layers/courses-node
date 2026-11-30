// import.mjs : fusionne des exports CSV d'emprunts en un JSON à importer
import { parseArgs } from "node:util";

const USAGE = `Usage : node import.mjs [options] <fichier.csv>...

Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.

Options :
  --sort <champ>  tri des emprunts : date (par défaut) ou title
  -h, --help      affiche cette aide`;

function readArgs() {
  return parseArgs({
    allowPositionals: true,
    options: {
      sort: { type: "string", default: "date" },
      help: { type: "boolean", short: "h" },
    },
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

console.error(`Fichiers à lire : ${positionals.join(", ")}`);
