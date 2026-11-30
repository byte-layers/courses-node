import { createServer } from "node:http";
import { readFile, writeFile } from "node:fs/promises";
import { join, extname } from "node:path";

const PORT = Number(process.env.PORT ?? 3043);
const DONNEES = join(import.meta.dirname, "data", "livres.json");
const PUBLIC = join(import.meta.dirname, "public");
const TYPES = { ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml" };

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
<head><meta charset="utf-8"><title>Livres</title><link rel="stylesheet" href="/static/style.css"></head>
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
    res.end('<!DOCTYPE html><title>Bibliothèque</title><link rel="stylesheet" href="/static/style.css"><h1>Bibliothèque</h1><p><a href="/livres">Les livres</a></p>');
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
  } else if (req.method === "POST" && url.pathname === "/livres") {
    let corps = "";
    req.on("data", (morceau) => {
      corps += morceau;
    });
    req.on("end", async () => {
      let livre;
      try {
        livre = JSON.parse(corps);
      } catch {
        res.writeHead(400, { "Content-Type": "application/json; charset=utf-8" });
        res.end(JSON.stringify({ erreur: "Le corps n'est pas du JSON" }));
        return;
      }
      if (typeof livre.titre !== "string" || typeof livre.auteur !== "string" || !Number.isInteger(livre.annee)) {
        res.writeHead(400, { "Content-Type": "application/json; charset=utf-8" });
        res.end(JSON.stringify({ erreur: "Il faut un titre, un auteur et une année" }));
        return;
      }
      const livres = JSON.parse(await readFile(DONNEES, "utf8"));
      const nouveau = { titre: livre.titre, auteur: livre.auteur, annee: livre.annee };
      livres.push(nouveau);
      await writeFile(DONNEES, JSON.stringify(livres, null, 2) + "\n");
      res.writeHead(201, { "Content-Type": "application/json; charset=utf-8", Location: "/livres" });
      res.end(JSON.stringify(nouveau));
    });
  } else if (req.method === "GET" && url.pathname.startsWith("/static/")) {
    const fichier = join(PUBLIC, url.pathname.slice("/static/".length));
    const type = TYPES[extname(fichier)];
    try {
      const contenu = await readFile(fichier);
      res.writeHead(200, { "Content-Type": type ?? "application/octet-stream" });
      res.end(contenu);
    } catch {
      res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
      res.end("Fichier introuvable\n");
    }
  } else {
    res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
    res.end("Page introuvable\n");
  }
});

server.listen(PORT, () => {
  console.log(`Serveur prêt : http://localhost:${PORT}`);
});
