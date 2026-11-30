// writer.mjs : écoute « enriched », écrit le JSON dans le dossier de sortie, émet « written »
import { writeFileSync } from "node:fs";
import { join, basename } from "node:path";

export function startWriter(bus, out) {
  bus.on("enriched", ({ file, books }) => {
    const path = join(out, `${basename(file, ".csv")}.json`);
    writeFileSync(path, JSON.stringify(books, null, 2) + "\n");
    bus.emit("written", { path });
  });
}
