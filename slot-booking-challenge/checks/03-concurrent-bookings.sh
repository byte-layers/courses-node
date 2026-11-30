#!/usr/bin/env bash
# Contrôle 03 : vingt réservations simultanées sur deux créneaux, une seule passe par créneau, et la base porte la règle
# Poids : 3
D=~/byte-layers/node/slots
P=3047
[ -f "$D/server.js" ] || { echo "ÉCHEC : il n'y a pas de server.js dans $D."; exit 1; }
T=$(mktemp -d)
trap 'kill "$PID" 2>/dev/null; wait "$PID" 2>/dev/null; rm -rf "$T"' EXIT
(cd "$D" && PORT=$P DATA_FILE="$T/donnees" exec node server.js) > "$T/journal" 2>&1 &
PID=$!
for _ in $(seq 1 50); do curl -s -o /dev/null "http://127.0.0.1:$P/" && break; sleep 0.1; done
curl -s -o /dev/null "http://127.0.0.1:$P/" || { echo "ÉCHEC : l'application ne répond pas sur le port $P avec PORT=$P. Son journal :"; tail -5 "$T/journal"; exit 1; }
# 1. La course : dix demandes de 10:00 et dix de 10:30, envoyées ensemble par fetch et Promise.all
node --input-type=module -e '
const port = process.argv[1];
const envoyer = (creneau, nom) => fetch(`http://127.0.0.1:${port}/reservations`, {
  method: "POST", redirect: "manual", body: new URLSearchParams({ creneau, nom }),
}).then((r) => r.status, () => 0);
const demandes = [];
for (let i = 1; i <= 10; i++) demandes.push(["10:00", `Client${i}`], ["10:30", `Cliente${i}`]);
const statuts = await Promise.all(demandes.map(([c, n]) => envoyer(c, n)));
for (const creneau of ["10:00", "10:30"]) {
  const siens = statuts.filter((_, i) => demandes[i][0] === creneau);
  const ok = siens.filter((s) => s === 302 || s === 303).length, refus = siens.filter((s) => s === 409).length;
  if (ok !== 1 || refus !== 9) { console.log(`ÉCHEC : sur dix réservations simultanées de ${creneau}, attendu 1 acceptée et 9 refusées (409) ; trouvé ${ok} acceptée(s) et ${refus} refusée(s).`); process.exit(1); }
}' "$P" || exit 1
# 2. La vraie preuve : la base refuse elle-même un second enregistrement de la même heure
head -c 15 "$T/donnees" 2>/dev/null | grep -q 'SQLite format 3' || { echo "ÉCHEC : le fichier donné par DATA_FILE n'est pas une base SQLite : les réservations doivent être dans une base node:sqlite."; exit 1; }
node -e '
const { DatabaseSync } = require("node:sqlite");
const db = new DatabaseSync(process.argv[1], { readOnly: true });
const fail = (m) => { console.log("ÉCHEC : " + m); process.exit(1); };
const q = (s) => `"${s.replaceAll("\"", "\"\"")}"`;
const tables = db.prepare("SELECT name FROM sqlite_master WHERE type = ? AND name NOT LIKE ?").all("table", "sqlite_%").map((t) => t.name);
// la table des réservations : celle qui garde un des noms envoyés ; la colonne de l’heure : celle qui y vaut 10:00
let cible;
for (const t of tables) {
  const cols = db.prepare(`PRAGMA table_info(${q(t)})`).all();
  const aNom = cols.some((c) => db.prepare(`SELECT 1 FROM ${q(t)} WHERE ${q(c.name)} LIKE ? LIMIT 1`).get("Client%"));
  const heure = cols.find((c) => db.prepare(`SELECT 1 FROM ${q(t)} WHERE ${q(c.name)} = ? LIMIT 1`).get("10:00"));
  if (aNom && heure) { cible = { t, col: heure.name, cols }; break; }
}
if (!cible) fail("aucune table de la base ne garde à la fois le nom du client et l’heure 10:00 : rangez chaque réservation avec son heure.");
const { t, col, cols } = cible;
const pk = cols.filter((c) => c.pk > 0);
const seule = (idx) => { const c = db.prepare(`PRAGMA index_info(${q(idx.name)})`).all(); return c.length === 1 && c[0].name === col; };
const unique = db.prepare(`PRAGMA index_list(${q(t)})`).all().filter((i) => i.unique).some(seule) || (pk.length === 1 && pk[0].name === col);
if (!unique) fail(`la colonne ${col} de la table ${t} n’a pas de contrainte d’unicité à elle seule (UNIQUE sur ${col}, ou clé primaire) : c’est la base qui doit refuser une seconde réservation de la même heure, pas une lecture préalable.`);
console.log(`Contrôle 03 réussi : une seule réservation passe par créneau, et ${t}.${col} est unique dans la base (3 points).`);' "$T/donnees"
