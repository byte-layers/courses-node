#!/usr/bin/env bash
# 01-modules.sh : Trois modules qui ne se connaissent pas (poids : 2)
D=~/byte-layers/node/inbox-watcher
command -v node >/dev/null 2>&1 || { echo "Node.js est introuvable : installez Node.js 24."; exit 1; }
for f in main.mjs reader.mjs enricher.mjs writer.mjs; do
  [ -f "$D/$f" ] || { echo "Attendu : $D/$f. Trouvé : rien. À regarder : les quatre fichiers du rendu attendu."; exit 1; }
done
for f in reader enricher writer; do
  for other in reader enricher writer; do
    [ "$f" = "$other" ] && continue
    if grep -Eq "from ['\"]\./$other(\.mjs)?['\"]|import\(['\"]\./$other" "$D/$f.mjs"; then
      echo "Attendu : $f.mjs ne connaît aucun autre module. Trouvé : il importe ./$other.mjs. À regarder : passez par les événements du bus."
      exit 1
    fi
  done
done
for f in reader enricher writer; do
  grep -Eq "from ['\"]\./$f(\.mjs)?['\"]" "$D/main.mjs" || { echo "Attendu : main.mjs importe ./$f.mjs. Trouvé : pas d'import. À regarder : c'est main.mjs qui branche les modules."; exit 1; }
done
T=$(mktemp -d)
trap 'kill $FAKE 2>/dev/null; wait $FAKE 2>/dev/null; rm -rf "$T"' EXIT
cat > "$T/fake.mjs" <<'EOF'
// Faux Open Library : réponses enregistrées le 2026-11-30, journal des requêtes
import { createServer } from "node:http";
import { appendFileSync } from "node:fs";
const DOCS = {
  "dune": { key: "/works/OL893414W", title: "Dune", author_name: ["Frank Herbert"], first_publish_year: 1965, isbn: ["2266320548"] },
  "hypérion": { key: "/works/OL1963268W", title: "Hyperion", author_name: ["Dan Simmons"], first_publish_year: 1989, isbn: ["8374805579"] },
  "les fourmis": { key: "/works/OL136531W", title: "Les fourmis", author_name: ["Bernard Werber"], first_publish_year: 1991, isbn: ["2226052577"] },
  "fondation": { key: "/works/OL32890850W", title: "Prélude à Fondation", author_name: ["Isaac Asimov"], first_publish_year: 1989, isbn: ["9782266256988"] },
};
createServer((req, res) => {
  const url = new URL(req.url, "http://localhost");
  const title = url.searchParams.get("title") ?? "";
  const start = Date.now();
  setTimeout(() => {
    appendFileSync(process.argv[3], JSON.stringify({ start, end: Date.now(), ua: req.headers["user-agent"] ?? "", title }) + "\n");
    const doc = url.pathname === "/search.json" ? DOCS[title.toLowerCase()] : undefined;
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ numFound: doc ? 1 : 0, start: 0, docs: doc ? [doc] : [] }));
  }, 150);
}).listen(Number(process.argv[2]), "127.0.0.1");
EOF
node "$T/fake.mjs" 3029 "$T/requests.log" & FAKE=$!
for _ in $(seq 1 30); do curl -s -o /dev/null "http://127.0.0.1:3029/" && break; sleep 0.2; done
# Chaque module est importé seul, branché sur un bus neuf, puis mis à l'épreuve par un événement ou un fichier
cat > "$T/probe.mjs" <<'EOF'
import { EventEmitter } from "node:events";
import { pathToFileURL } from "node:url";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
const [file, kind, dir] = process.argv.slice(2);
const fail = (m) => { console.log(m); process.exit(1); };
let mod;
try { mod = await import(pathToFileURL(file).href); } catch (e) { fail(`Attendu : ${kind}.mjs qui se charge seul. Trouvé : ${e.message}`); }
const start = Object.values(mod).find((v) => typeof v === "function");
if (!start) fail(`Attendu : ${kind}.mjs exporte une fonction qui reçoit le bus. Trouvé : aucune fonction exportée.`);
const bus = new EventEmitter();
bus.on("error", (e) => console.error(`erreur : ${e.message}`));
const WAIT = {
  enricher: "Attendu : enricher.mjs, seul sur un bus neuf, répond à « parsed » par « enriched ». Trouvé : rien en 10 s.",
  writer: "Attendu : writer.mjs, seul sur un bus neuf, écrit essai.json dans le dossier de sortie quand il reçoit « enriched ». Trouvé : rien en 10 s.",
  reader: "Attendu : reader.mjs, seul sur un bus neuf, émet « parsed » quand un CSV arrive dans le dossier surveillé. Trouvé : rien en 10 s.",
};
setTimeout(() => fail(WAIT[kind]), 10000);
if (kind === "enricher") {
  bus.on("enriched", (p) => {
    if (p?.file !== "essai.csv" || !Array.isArray(p.books) || p.books.length !== 1 || p.books[0]?.title !== "Dune")
      fail("Attendu : « enriched » avec { file: \"essai.csv\", books: [un résultat pour Dune] }. Trouvé : " + JSON.stringify(p));
    process.exit(0);
  });
  start(bus, dir);
  bus.emit("parsed", { file: "essai.csv", books: [{ title: "Dune", author: "Frank Herbert" }] });
}
if (kind === "writer") {
  start(bus, dir);
  const books = [{ title: "Dune", author: "Frank Herbert", found: false }];
  bus.emit("enriched", { file: "essai.csv", books });
  const target = join(dir, "essai.json");
  setInterval(() => {
    if (!existsSync(target)) return;
    let data;
    try { data = JSON.parse(readFileSync(target, "utf8")); } catch { return; }
    if (JSON.stringify(data) !== JSON.stringify(books)) fail("Attendu : essai.json contient le tableau books reçu. Trouvé : " + JSON.stringify(data));
    process.exit(0);
  }, 100);
}
if (kind === "reader") {
  bus.on("parsed", (p) => {
    const b = p?.books;
    if (p?.file !== "essai.csv" || !Array.isArray(b) || b.length !== 2 || b[1]?.title !== "Hypérion" || b[1]?.author !== "Dan Simmons")
      fail("Attendu : « parsed » avec { file: \"essai.csv\", books: [{ title, author }, …] }, deux livres. Trouvé : " + JSON.stringify(p));
    process.exit(0);
  });
  start(bus, dir);
  setTimeout(() => writeFileSync(join(dir, "essai.csv"), "title,author\nDune,Frank Herbert\nHypérion,Dan Simmons\n"), 500);
}
EOF
for f in enricher writer reader; do
  mkdir -p "$T/$f"
  (cd "$D" && OPENLIBRARY_URL=http://127.0.0.1:3029 node "$T/probe.mjs" "$D/$f.mjs" "$f" "$T/$f") 2> "$T/$f.err" || { tail -3 "$T/$f.err"; exit 1; }
done
echo "Objectif 1 (2 points) : chaque module, importé seul sur un bus neuf, fait son travail ; seul main.mjs les connaît."
