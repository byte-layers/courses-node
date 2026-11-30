// fake-openlibrary.mjs : un faux Open Library, pour tester sans le réseau
// Réponses enregistrées sur openlibrary.org le 2026-11-30 (listes d'ISBN raccourcies).
// Usage : node tools/fake-openlibrary.mjs [port] [journal]
import { createServer } from "node:http";
import { appendFileSync } from "node:fs";

const port = Number(process.argv[2] ?? 3025);
const log = process.argv[3];
const DOCS = {
  "dune": {"key": "/works/OL893414W", "title": "Dune", "author_name": ["Frank Herbert"], "first_publish_year": 1965, "isbn": ["2266320548", "6586064694", "9029002573"]},
  "l'étranger": {"key": "/works/OL1230613W", "title": "L’étranger", "author_name": ["Albert Camus"], "first_publish_year": 1942, "isbn": ["9798842233755", "1515141675", "1535093072"]},
  "les fourmis": {"key": "/works/OL136531W", "title": "Les fourmis", "author_name": ["Bernard Werber"], "first_publish_year": 1991, "isbn": ["2226052577", "9755710329", "9782253063339"]},
  "fondation": {"key": "/works/OL32890850W", "title": "Prélude à Fondation", "author_name": ["Isaac Asimov"], "first_publish_year": 1989, "isbn": ["9782266256988", "226625698X"]},
  "hypérion": {"key": "/works/OL1963268W", "title": "Hyperion", "author_name": ["Dan Simmons"], "first_publish_year": 1989, "isbn": ["8374805579", "9780553283686", "1491514973"]},
};

createServer((req, res) => {
  const url = new URL(req.url, "http://localhost");
  const title = url.searchParams.get("title") ?? "";
  const start = Date.now();
  setTimeout(() => {
    if (log) {
      const line = { start, end: Date.now(), ua: req.headers["user-agent"] ?? "", title };
      appendFileSync(log, JSON.stringify(line) + "\n");
    }
    if (url.pathname !== "/search.json") {
      res.writeHead(404).end();
    } else if (title === "Erreur 503") {
      res.writeHead(503, { "Content-Type": "text/plain" }).end("Service Unavailable");
    } else {
      const doc = DOCS[title.toLowerCase()];
      const body = { numFound: doc ? 1 : 0, start: 0, docs: doc ? [doc] : [] };
      res.writeHead(200, { "Content-Type": "application/json" }).end(JSON.stringify(body));
    }
  }, 150);
}).listen(port, "127.0.0.1", () => console.error(`Faux Open Library sur http://127.0.0.1:${port}`));
