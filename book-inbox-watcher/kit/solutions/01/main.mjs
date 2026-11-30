// main.mjs : branche les trois modules sur un même bus d'événements
import { EventEmitter } from "node:events";
import { mkdirSync } from "node:fs";
import { startReader } from "./reader.mjs";
import { startEnricher } from "./enricher.mjs";
import { startWriter } from "./writer.mjs";

const [inbox = "inbox", out = "out"] = process.argv.slice(2);
mkdirSync(inbox, { recursive: true });
mkdirSync(out, { recursive: true });

const bus = new EventEmitter();
bus.on("error", (error) => console.error(`erreur : ${error.message}`));
bus.on("parsed", ({ file, books }) => console.error(`lu : ${file} (${books.length} livres)`));
bus.on("written", ({ path }) => console.error(`écrit : ${path}`));

startWriter(bus, out);
startEnricher(bus);
startReader(bus, inbox);
console.error(`Surveille ${inbox}/, écrit dans ${out}/ (Ctrl+C pour arrêter)`);
