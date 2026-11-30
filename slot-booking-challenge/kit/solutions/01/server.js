// Version 1 : les réservations dans un fichier JSON, sans aucun contrôle
import express from "express";
import { readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";

const PORT = Number(process.env.PORT ?? 3046);
const DATA_FILE = process.env.DATA_FILE ?? join(import.meta.dirname, "reservations.json");
const HEURES = ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30"];

async function lire() {
  try {
    return JSON.parse(await readFile(DATA_FILE, "utf8"));
  } catch {
    return [];
  }
}

async function creneaux() {
  const reservations = await lire();
  return HEURES.map((heure) => ({ heure, libre: !reservations.some((r) => r.heure === heure) }));
}

const app = express();
app.set("view engine", "ejs");
app.set("views", join(import.meta.dirname, "views"));
app.use(express.urlencoded());

app.get("/", async (req, res) => {
  res.render("index", { creneaux: await creneaux(), erreur: null });
});

app.get("/creneaux.json", async (req, res) => {
  res.json(await creneaux());
});

app.post("/reservations", async (req, res) => {
  const heures = [req.body.creneau ?? []].flat();
  const reservations = await lire();
  for (const heure of heures) {
    reservations.push({ heure, nom: req.body.nom });
  }
  await writeFile(DATA_FILE, JSON.stringify(reservations, null, 2));
  res.redirect(303, "/");
});

app.listen(PORT, () => console.log(`Réservations : http://localhost:${PORT}`));
