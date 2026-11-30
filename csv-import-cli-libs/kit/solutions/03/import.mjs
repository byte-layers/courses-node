// import.mjs : la même fusion, avec commander et csv-parse
import { Command, Option } from "commander";

const program = new Command()
  .name("import")
  .description("Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.")
  .argument("<fichiers...>", "les exports CSV à fusionner")
  .addOption(new Option("--sort <champ>", "tri des emprunts").choices(["date", "title"]).default("date"))
  .parse();

const files = program.args;
const { sort } = program.opts();
console.error(`Fichiers à lire : ${files.join(", ")} (tri : ${sort})`);
