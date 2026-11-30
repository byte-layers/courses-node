"""Outil d'auteur (pas pour l'apprenant) : écrit les contrôles book-inbox-watcher/checks/NN-*.sh du challenge, à
partir d'un prélude commun (le faux Open Library et le lancement de main.mjs). Les blocs verify de
book-inbox-watcher/.layers/index.md reprennent ces scripts tels quels : après une modification, lancer
`python3 tools/checks/book-inbox-watcher.py --sync` depuis la racine du dépôt, qui écrit les scripts et les recopie
dans leurs blocs."""
import re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[2] / "book-inbox-watcher" / "checks"

FAKE = r'''cat > "$T/fake.mjs" <<'EOF'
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
EOF'''

PRELUDE = r'''D=~/byte-layers/node/inbox-watcher
command -v node >/dev/null 2>&1 || { echo "Node.js est introuvable : installez Node.js 24."; exit 1; }
for f in main.mjs reader.mjs enricher.mjs writer.mjs; do
  [ -f "$D/$f" ] || { echo "Attendu : $D/$f. Trouvé : rien. À regarder : les quatre fichiers du rendu attendu."; exit 1; }
done
T=$(mktemp -d)
trap 'kill $MAIN $FAKE 2>/dev/null; wait $MAIN $FAKE 2>/dev/null; rm -rf "$T"' EXIT
%(fake)s
node "$T/fake.mjs" %(port)s "$T/requests.log" & FAKE=$!
mkdir -p "$T/inbox" "$T/out" && touch "$T/requests.log"
(cd "$D" && OPENLIBRARY_URL=http://127.0.0.1:%(port)s exec node main.mjs "$T/inbox" "$T/out") 2> "$T/main.err" & MAIN=$!
sleep 1
kill -0 $MAIN 2>/dev/null || { echo "Attendu : main.mjs qui tourne et surveille. Trouvé : il s'est arrêté. À regarder :"; head -5 "$T/main.err"; exit 1; }'''

WAIT = r'''# Attend un fichier de sortie, 20 s au plus
wait_for() { for _ in $(seq 1 40); do [ -s "$1" ] && return 0; sleep 0.5; done; return 1; }'''

CHECKS = {
"01-modules.sh": ("Trois modules qui ne se connaissent pas", 2, r'''D=~/byte-layers/node/inbox-watcher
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
%(fake)s
node "$T/fake.mjs" %(port)s "$T/requests.log" & FAKE=$!
for _ in $(seq 1 30); do curl -s -o /dev/null "http://127.0.0.1:%(port)s/" && break; sleep 0.2; done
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
  (cd "$D" && OPENLIBRARY_URL=http://127.0.0.1:%(port)s node "$T/probe.mjs" "$D/$f.mjs" "$f" "$T/$f") 2> "$T/$f.err" || { tail -3 "$T/$f.err"; exit 1; }
done
echo "Objectif 1 (2 points) : chaque module, importé seul sur un bus neuf, fait son travail ; seul main.mjs les connaît."'''),
"02-pipeline.sh": ("Un CSV déposé devient un JSON enrichi", 4, PRELUDE + "\n" + WAIT + r'''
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
echo "Objectif 2 (4 points) : le CSV déposé dans inbox/ devient out/lot-1.json, enrichi, et le programme continue de surveiller."'''),
"03-polite.sh": ("Poli avec l'API, même pour deux fichiers à la fois", 2, PRELUDE + "\n" + WAIT + r'''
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
EOF'''),
"04-errors.sh": ("Un fichier refusé n'arrête rien", 2, PRELUDE + "\n" + WAIT + r'''
printf 'titre;auteur\nDune;Frank Herbert\n' > "$T/casse.csv"
cp "$T/casse.csv" "$T/inbox/casse.csv"
sleep 2
kill -0 $MAIN 2>/dev/null || { echo "Attendu : main.mjs toujours en marche après un CSV sans colonnes title et author. Trouvé : il s'est arrêté. À regarder :"; tail -5 "$T/main.err"; exit 1; }
grep -q "casse" "$T/main.err" || { echo "Attendu : un message sur la sortie d'erreur qui nomme casse.csv. Trouvé :"; head -5 "$T/main.err"; exit 1; }
[ -e "$T/out/casse.json" ] && { echo "Attendu : aucun JSON pour un fichier refusé. Trouvé : out/casse.json."; exit 1; }
printf 'title,author\nLes Fourmis,Bernard Werber\n' > "$T/apres.csv"
cp "$T/apres.csv" "$T/inbox/apres.csv"
wait_for "$T/out/apres.json" || { echo "Attendu : out/apres.json, déposé après le fichier refusé. Trouvé : rien."; exit 1; }
echo "Objectif 4 (2 points) : casse.csv est refusé avec un message, et le fichier suivant est traité."'''),
}

def script(name):
    title, weight, body = CHECKS[name]
    body = body % {"fake": FAKE, "port": PORTS[name]} if "%(" in body else body
    return f"# {name} : {title} (poids : {weight})\n{body}\n"

PORTS = {"02-pipeline.sh": 3026, "03-polite.sh": 3027, "04-errors.sh": 3028, "01-modules.sh": 3029}

for name in CHECKS:
    (HERE / name).write_text("#!/usr/bin/env bash\n" + script(name), encoding="utf-8")
    (HERE / name).chmod(0o755)

if "--sync" in sys.argv:
    index = HERE.parent / ".layers" / "index.md"
    text = index.read_text(encoding="utf-8")
    for name in CHECKS:
        marker = f"# {name} :"
        new = script(name)
        pattern = re.compile(r"(```verify\n)" + re.escape(marker) + r".*?(\n```\n)", re.S)
        text, n = pattern.subn(lambda m: m[1] + new.rstrip("\n") + m[2], text)
        print(name, "synchronisé" if n else "bloc absent")
    index.write_text(text, encoding="utf-8")
