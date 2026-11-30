import express from "express";

const PORT = Number(process.env.PORT ?? 3044);
const app = express();

app.get("/", (req, res) => {
  res.send("<h1>Emprunts de la bibliothèque</h1>");
});

app.listen(PORT, () => {
  console.log(`Site prêt : http://localhost:${PORT}`);
});
