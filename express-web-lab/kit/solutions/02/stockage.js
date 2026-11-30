// Chemin A : les emprunts dans un fichier JSON
import { readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";

const FICHIER = join(import.meta.dirname, "data", "emprunts.json");

export async function lister() {
  return JSON.parse(await readFile(FICHIER, "utf8"));
}

export async function trouver(id) {
  const emprunts = await lister();
  return emprunts.find((e) => e.id === id);
}

export async function ajouter({ livre, lecteur, retour }) {
  const emprunts = await lister();
  const id = Math.max(0, ...emprunts.map((e) => e.id)) + 1;
  const emprunt = { id, livre, lecteur, retour };
  emprunts.push(emprunt);
  await writeFile(FICHIER, JSON.stringify(emprunts, null, 2) + "\n");
  return emprunt;
}
