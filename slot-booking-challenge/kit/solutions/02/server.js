// Version 2 : un fichier JSON, et un créneau pris est refusé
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
  const nom = (req.body.nom ?? "").trim();
  if (!nom || heures.length === 0 || heures.some((h) => !HEURES.includes(h))) {
    res.status(400).render("index", { creneaux: await creneaux(), erreur: "Choisissez au moins un créneau et donnez votre nom." });
    return;
  }
  const reservations = await lire();
  for (const heure of heures) {
    if (reservations.some((r) => r.heure === heure)) {
      res.status(409).render("index", { creneaux: await creneaux(), erreur: `Le créneau de ${heure} est déjà réservé.` });
      return;
    }
    reservations.push({ heure, nom });
  }
  await writeFile(DATA_FILE, JSON.stringify(reservations, null, 2));
  res.redirect(303, "/");
});

app.listen(PORT, () => console.log(`Réservations : http://localhost:${PORT}`));
