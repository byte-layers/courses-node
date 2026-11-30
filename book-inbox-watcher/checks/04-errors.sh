#!/usr/bin/env bash
# 04-errors.sh : Un fichier refusé n'arrête rien (poids : 2)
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
node "$T/fake.mjs" 3028 "$T/requests.log" & FAKE=$!
mkdir -p "$T/inbox" "$T/out" && touch "$T/requests.log"
(cd "$D" && OPENLIBRARY_URL=http://127.0.0.1:3028 exec node main.mjs "$T/inbox" "$T/out") 2> "$T/main.err" & MAIN=$!
sleep 1
kill -0 $MAIN 2>/dev/null || { echo "Attendu : main.mjs qui tourne et surveille. Trouvé : il s'est arrêté. À regarder :"; head -5 "$T/main.err"; exit 1; }
# Attend un fichier de sortie, 20 s au plus
wait_for() { for _ in $(seq 1 40); do [ -s "$1" ] && return 0; sleep 0.5; done; return 1; }
printf 'titre;auteur\nDune;Frank Herbert\n' > "$T/casse.csv"
cp "$T/casse.csv" "$T/inbox/casse.csv"
sleep 2
kill -0 $MAIN 2>/dev/null || { echo "Attendu : main.mjs toujours en marche après un CSV sans colonnes title et author. Trouvé : il s'est arrêté. À regarder :"; tail -5 "$T/main.err"; exit 1; }
grep -q "casse" "$T/main.err" || { echo "Attendu : un message sur la sortie d'erreur qui nomme casse.csv. Trouvé :"; head -5 "$T/main.err"; exit 1; }
[ -e "$T/out/casse.json" ] && { echo "Attendu : aucun JSON pour un fichier refusé. Trouvé : out/casse.json."; exit 1; }
printf 'title,author\nLes Fourmis,Bernard Werber\n' > "$T/apres.csv"
cp "$T/apres.csv" "$T/inbox/apres.csv"
wait_for "$T/out/apres.json" || { echo "Attendu : out/apres.json, déposé après le fichier refusé. Trouvé : rien."; exit 1; }
echo "Objectif 4 (2 points) : casse.csv est refusé avec un message, et le fichier suivant est traité."
