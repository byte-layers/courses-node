import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { join } from "node:path";

const PORT = Number(process.env.PORT ?? 3043);
const DONNEES = join(import.meta.dirname, "data", "livres.json");

// Remplace les caractères qui ont un sens en HTML
function echapper(texte) {
  return String(texte)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function pageLivres(livres) {
  const lignes = livres
    .map((l) => `<tr><td>${echapper(l.titre)}</td><td>${echapper(l.auteur)}</td><td>${l.annee}</td></tr>`)
    .join("\n");
  return `<!DOCTYPE html>
<html lang="fr">
<head><meta charset="utf-8"><title>Livres</title></head>
<body>
<h1>Livres</h1>
<table>
<tr><th>Titre</th><th>Auteur</th><th>Année</th></tr>
${lignes}
</table>
</body>
</html>`;
}

const server = createServer(async (req, res) => {
  console.log(req.method, req.url);
  const url = new URL(req.url, `http://${req.headers.host}`);

  if (req.method === "GET" && url.pathname === "/") {
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
    res.end("<!DOCTYPE html><title>Bibliothèque</title><h1>Bibliothèque</h1>");
  } else if (req.method === "GET" && (url.pathname === "/livres" || url.pathname === "/livres.json")) {
    let livres = JSON.parse(await readFile(DONNEES, "utf8"));
    const auteur = url.searchParams.get("auteur");
    if (auteur) {
      livres = livres.filter((l) => l.auteur.toLowerCase().includes(auteur.toLowerCase()));
    }
    const veutJson = url.pathname === "/livres.json" || (req.headers.accept ?? "").includes("application/json");
    if (veutJson) {
      res.writeHead(200, { "Content-Type": "application/json; charset=utf-8" });
      res.end(JSON.stringify(livres));
    } else {
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
      res.end(pageLivres(livres));
    }
  } else {
    res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
    res.end("Page introuvable\n");
  }
});

server.listen(PORT, () => {
  console.log(`Serveur prêt : http://localhost:${PORT}`);
});
