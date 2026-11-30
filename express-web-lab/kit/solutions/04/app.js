import express from "express";
import { join } from "node:path";
import { lister, ajouter } from "./stockage.js";

const PORT = Number(process.env.PORT ?? 3044);
const app = express();

app.set("view engine", "ejs");
app.set("views", join(import.meta.dirname, "views"));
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

app.listen(PORT, () => {
  console.log(`Site prêt : http://localhost:${PORT}`);
});
