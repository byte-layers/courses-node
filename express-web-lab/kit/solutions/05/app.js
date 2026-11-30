import express from "express";
import { join } from "node:path";
import { lister, ajouter, trouver } from "./stockage.js";

const PORT = Number(process.env.PORT ?? 3044);
const app = express();

app.set("view engine", "ejs");
app.set("views", join(import.meta.dirname, "views"));

// Journal : une ligne par requête, avec son statut et sa durée
app.use((req, res, next) => {
  const debut = Date.now();
  res.on("finish", () => {
    console.log(req.method, req.originalUrl, res.statusCode, `${Date.now() - debut} ms`);
  });
  next();
});
app.use(express.static(join(import.meta.dirname, "public")));
app.use(express.urlencoded());

app.get("/", (req, res) => {
  res.send("<h1>Emprunts de la bibliothèque</h1>");
});

app.get("/emprunts", async (req, res) => {
  const emprunts = await lister();
  res.render("emprunts", { emprunts });
});

app.get("/emprunts/nouveau", (req, res) => {
  res.render("nouveau", { erreur: null, valeurs: {} });
});

app.get("/emprunts/:id", async (req, res) => {
  const emprunt = await trouver(Number(req.params.id));
  if (!emprunt) {
    res.status(404).render("introuvable");
    return;
  }
  res.render("emprunt", { emprunt });
});

app.post("/emprunts", async (req, res) => {
  const { livre, lecteur, retour } = req.body;
  if (!livre || !lecteur || !retour) {
    res.status(400).render("nouveau", { erreur: "Les trois champs sont obligatoires.", valeurs: req.body });
    return;
  }
  await ajouter({ livre, lecteur, retour });
  res.redirect("/emprunts");
});

app.get("/emprunts.json", async (req, res) => {
  res.json(await lister());
});

app.use((req, res) => {
  res.status(404).render("introuvable");
});

app.listen(PORT, () => {
  console.log(`Site prêt : http://localhost:${PORT}`);
});
