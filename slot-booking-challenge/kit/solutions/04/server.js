// Version 4 : une base SQLite, une contrainte d'unicité et une transaction
import express from "express";
import { DatabaseSync } from "node:sqlite";
import { join } from "node:path";

const PORT = Number(process.env.PORT ?? 3046);
const DATA_FILE = process.env.DATA_FILE ?? join(import.meta.dirname, "reservations.db");
const HEURES = ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30"];

const db = new DatabaseSync(DATA_FILE);
db.exec(`CREATE TABLE IF NOT EXISTS reservations (
  id INTEGER PRIMARY KEY,
  heure TEXT NOT NULL UNIQUE,
  nom TEXT NOT NULL
)`);

function creneaux() {
  const prises = db.prepare("SELECT heure FROM reservations").all().map((r) => r.heure);
  return HEURES.map((heure) => ({ heure, libre: !prises.includes(heure) }));
}

const app = express();
app.set("view engine", "ejs");
app.set("views", join(import.meta.dirname, "views"));
app.use(express.urlencoded());

app.get("/", (req, res) => {
  res.render("index", { creneaux: creneaux(), erreur: null });
});

app.get("/creneaux.json", (req, res) => {
  res.json(creneaux());
});

app.post("/reservations", (req, res) => {
  const heures = [req.body.creneau ?? []].flat();
  const nom = (req.body.nom ?? "").trim();
  if (!nom || heures.length === 0 || heures.some((h) => !HEURES.includes(h))) {
    res.status(400).render("index", { creneaux: creneaux(), erreur: "Choisissez au moins un créneau et donnez votre nom." });
    return;
  }
  const inserer = db.prepare("INSERT INTO reservations (heure, nom) VALUES (?, ?)");
  db.exec("BEGIN IMMEDIATE");
  for (const heure of heures) {
    try {
      inserer.run(heure, nom);
    } catch (erreur) {
      db.exec("ROLLBACK");
      if (erreur.errcode !== 2067) throw erreur; // 2067 : SQLITE_CONSTRAINT_UNIQUE
      res.status(409).render("index", { creneaux: creneaux(), erreur: `Le créneau de ${heure} est déjà réservé.` });
      return;
    }
  }
  db.exec("COMMIT");
  res.redirect(303, "/");
});

app.listen(PORT, () => console.log(`Réservations : http://localhost:${PORT}`));
