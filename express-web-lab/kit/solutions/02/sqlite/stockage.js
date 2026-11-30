// Chemin B : les emprunts dans une base SQLite, avec node:sqlite
import { DatabaseSync } from "node:sqlite";
import { join } from "node:path";

const db = new DatabaseSync(join(import.meta.dirname, "emprunts.db"));

db.exec(`CREATE TABLE IF NOT EXISTS emprunts (
  id INTEGER PRIMARY KEY,
  livre TEXT NOT NULL,
  lecteur TEXT NOT NULL,
  retour TEXT NOT NULL
)`);

// Une base neuve reçoit les trois emprunts de départ
if (db.prepare("SELECT COUNT(*) AS n FROM emprunts").get().n === 0) {
  const inserer = db.prepare("INSERT INTO emprunts (livre, lecteur, retour) VALUES (?, ?, ?)");
  inserer.run("Dune", "Karim", "2026-12-14");
  inserer.run("Fondation", "Léa", "2026-12-03");
  inserer.run("Les Fourmis", "Tomas", "2026-12-10");
}

export async function lister() {
  return db.prepare("SELECT id, livre, lecteur, retour FROM emprunts ORDER BY id").all();
}

export async function trouver(id) {
  return db.prepare("SELECT id, livre, lecteur, retour FROM emprunts WHERE id = ?").get(id);
}

export async function ajouter({ livre, lecteur, retour }) {
  const resultat = db
    .prepare("INSERT INTO emprunts (livre, lecteur, retour) VALUES (?, ?, ?)")
    .run(livre, lecteur, retour);
  return { id: Number(resultat.lastInsertRowid), livre, lecteur, retour };
}
