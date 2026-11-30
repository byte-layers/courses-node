// reader.mjs : surveille le dossier d'arrivée, lit chaque CSV, émet « parsed »
import { watch, readFileSync, existsSync, mkdirSync, renameSync } from "node:fs";
import { join } from "node:path";

function parseBooks(text, file) {
  const lines = text.replace(/^﻿/, "").split(/\r?\n/).filter((line) => line.trim() !== "");
  const header = (lines[0] ?? "").split(",").map((name) => name.trim().toLowerCase());
  const titleAt = header.indexOf("title");
  const authorAt = header.indexOf("author");
  if (titleAt < 0 || authorAt < 0) throw new Error(`${file} : il faut les colonnes title et author`);
  return lines.slice(1).map((line) => {
    const fields = line.split(",").map((field) => field.trim());
    return { title: fields[titleAt], author: fields[authorAt] };
  });
}

export function startReader(bus, inbox) {
  const done = join(inbox, "done");
  mkdirSync(done, { recursive: true });
  const pending = new Map();
  watch(inbox, (event, name) => {
    if (!name || !name.endsWith(".csv")) return;
    // fs.watch prévient souvent deux fois : on attend que le fichier se calme
    clearTimeout(pending.get(name));
    pending.set(name, setTimeout(() => {
      pending.delete(name);
      const path = join(inbox, name);
      if (!existsSync(path)) return;
      try {
        const books = parseBooks(readFileSync(path, "utf8"), name);
        renameSync(path, join(done, name));
        bus.emit("parsed", { file: name, books });
      } catch (error) {
        renameSync(path, join(done, name));
        bus.emit("error", error);
      }
    }, 200));
  });
}
