#!/usr/bin/env bash
# 03-polite.sh : Poli avec l'API, même pour deux fichiers à la fois (poids : 2)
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
node "$T/fake.mjs" 3027 "$T/requests.log" & FAKE=$!
mkdir -p "$T/inbox" "$T/out" && touch "$T/requests.log"
(cd "$D" && OPENLIBRARY_URL=http://127.0.0.1:3027 exec node main.mjs "$T/inbox" "$T/out") 2> "$T/main.err" & MAIN=$!
sleep 1
kill -0 $MAIN 2>/dev/null || { echo "Attendu : main.mjs qui tourne et surveille. Trouvé : il s'est arrêté. À regarder :"; head -5 "$T/main.err"; exit 1; }
# Attend un fichier de sortie, 20 s au plus
wait_for() { for _ in $(seq 1 40); do [ -s "$1" ] && return 0; sleep 0.5; done; return 1; }
printf 'title,author\nDune,Frank Herbert\nHypérion,Dan Simmons\n' > "$T/lot-a.csv"
printf 'title,author\nLes Fourmis,Bernard Werber\nFondation,Isaac Asimov\n' > "$T/lot-b.csv"
cp "$T/lot-a.csv" "$T/lot-b.csv" "$T/inbox/"
wait_for "$T/out/lot-a.json" && wait_for "$T/out/lot-b.json" || { echo "Attendu : out/lot-a.json et out/lot-b.json, pour deux fichiers déposés ensemble. Trouvé :"; ls "$T/out"; head -5 "$T/main.err"; exit 1; }
sleep 1
node - "$T/requests.log" <<'EOF'
const lines = require("fs").readFileSync(process.argv[2], "utf8").trim().split("\n").filter(Boolean).map(JSON.parse);
lines.sort((a, b) => a.start - b.start);
const titles = lines.map((l) => l.title);
if (lines.length !== 4) { console.log("Attendu : 4 requêtes, une par livre. Trouvé : " + lines.length + " (" + titles.join(", ") + "). À regarder : un fichier traité deux fois (fs.watch prévient souvent deux fois)."); process.exit(1); }
const ua = lines[0].ua;
if (!/@/.test(ua) || /^node$/i.test(ua)) { console.log("Attendu : un en-tête User-Agent avec le nom de l'outil et une adresse e-mail. Trouvé : « " + ua + " »."); process.exit(1); }
for (let i = 1; i < lines.length; i++) {
  if (lines[i].start < lines[i - 1].end) { console.log("Attendu : une requête à la fois. Trouvé : « " + lines[i].title + " » envoyée avant la réponse à « " + lines[i - 1].title + " ». À regarder : deux fichiers arrivés ensemble passent par une même file d'attente."); process.exit(1); }
  const gap = lines[i].start - lines[i - 1].end;
  if (gap < 900) { console.log("Attendu : une pause d'au moins une seconde entre deux requêtes. Trouvé : " + gap + " ms entre « " + lines[i - 1].title + " » et « " + lines[i].title + " »."); process.exit(1); }
}
console.log("Objectif 3 (2 points) : 4 requêtes pour 4 livres, une à la fois, à plus d'une seconde d'écart, avec un User-Agent qui identifie l'outil.");
EOF
