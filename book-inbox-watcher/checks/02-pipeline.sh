#!/usr/bin/env bash
# 02-pipeline.sh : Un CSV déposé devient un JSON enrichi (poids : 4)
D=~/byte-layers/node/inbox-watcher
command -v node >/dev/null 2>&1 || { echo "Node.js est introuvable : installez Node.js 24."; exit 1; }
for f in main.mjs reader.mjs enricher.mjs writer.mjs; do
  [ -f "$D/$f" ] || { echo "Attendu : $D/$f. Trouvé : rien. À regarder : les quatre fichiers du rendu attendu."; exit 1; }
done
T=$(mktemp -d)
trap 'kill $MAIN $FAKE 2>/dev/null; wait $MAIN $FAKE 2>/dev/null; rm -rf "$T"' EXIT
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
node "$T/fake.mjs" 3026 "$T/requests.log" & FAKE=$!
mkdir -p "$T/inbox" "$T/out" && touch "$T/requests.log"
(cd "$D" && OPENLIBRARY_URL=http://127.0.0.1:3026 exec node main.mjs "$T/inbox" "$T/out") 2> "$T/main.err" & MAIN=$!
sleep 1
kill -0 $MAIN 2>/dev/null || { echo "Attendu : main.mjs qui tourne et surveille. Trouvé : il s'est arrêté. À regarder :"; head -5 "$T/main.err"; exit 1; }
# Attend un fichier de sortie, 20 s au plus
wait_for() { for _ in $(seq 1 40); do [ -s "$1" ] && return 0; sleep 0.5; done; return 1; }
printf 'title,author\nDune,Frank Herbert\nHypérion,Dan Simmons\nUn livre qui n existe pas,Personne\n' > "$T/lot-1.csv"
cp "$T/lot-1.csv" "$T/inbox/lot-1.csv"
wait_for "$T/out/lot-1.json" || { echo "Attendu : $T/out/lot-1.json, 20 s après le dépôt de lot-1.csv. Trouvé : rien. À regarder, la sortie d'erreur de main.mjs :"; head -8 "$T/main.err"; exit 1; }
sleep 0.5
node - "$T/out/lot-1.json" <<'EOF' || exit 1
const fs = require("fs");
let data;
try { data = JSON.parse(fs.readFileSync(process.argv[2], "utf8")); }
catch (e) { console.log("Attendu : out/lot-1.json, un JSON valide. Trouvé : " + e.message); process.exit(1); }
if (!Array.isArray(data) || data.length !== 3) { console.log("Attendu : un tableau de 3 livres. Trouvé : " + (Array.isArray(data) ? data.length + " élément(s)" : typeof data) + "."); process.exit(1); }
const dune = data.find((b) => b.title === "Dune");
if (!dune || dune.found !== true || dune.workKey !== "/works/OL893414W" || dune.firstPublishYear !== 1965 || dune.isbn !== "2266320548") {
  console.log("Attendu : Dune avec found: true, workKey /works/OL893414W, firstPublishYear 1965, isbn 2266320548. Trouvé : " + JSON.stringify(dune)); process.exit(1);
}
const none = data.find((b) => b.title === "Un livre qui n existe pas");
if (!none || none.found !== false) { console.log("Attendu : le livre introuvable gardé, avec found: false. Trouvé : " + JSON.stringify(none)); process.exit(1); }
EOF
kill -0 $MAIN 2>/dev/null || { echo "Attendu : main.mjs qui continue de surveiller après un fichier. Trouvé : il s'est arrêté."; exit 1; }
echo "Objectif 2 (4 points) : le CSV déposé dans inbox/ devient out/lot-1.json, enrichi, et le programme continue de surveiller."
