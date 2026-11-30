#!/usr/bin/env bash
# Contrôle 01 : l'API répond aux cinq routes de sa ressource, et écrit dans DATA_FILE
# Poids : 4
D=~/byte-layers/node/api-challenge
P=3056
[ -f "$D/api/package.json" ] || { echo "ÉCHEC : il n'y a pas de api/package.json dans $D."; exit 1; }
[ -d "$D/api/node_modules" ] || { echo "ÉCHEC : les dépendances de l'API ne sont pas installées : lancez npm install dans $D/api."; exit 1; }
curl -s -m 1 -o /dev/null "http://127.0.0.1:$P/" && { echo "ÉCHEC : le port $P, que le contrôle utilise pour lancer votre API, est déjà pris."; exit 1; }
T=$(mktemp -d)
(cd "$D/api" && PORT=$P DATA_FILE="$T/data.json" exec npm start --silent) > "$T/journal" 2>&1 &
PID=$!
killtree() { for c in $(pgrep -P "$1"); do killtree "$c"; done; kill "$1" 2>/dev/null; }
trap 'killtree $PID; wait $PID 2>/dev/null; rm -rf "$T"' EXIT
for _ in $(seq 1 60); do curl -s -m 1 -o /dev/null "http://127.0.0.1:$P/" && break; sleep 0.25; done
curl -s -m 1 -o /dev/null "http://127.0.0.1:$P/" || { echo "ÉCHEC : npm start, lancé avec PORT=$P, ne répond pas sur ce port. Son journal :"; tail -5 "$T/journal"; exit 1; }
B="http://127.0.0.1:$P"
if [ "$(curl -s -o /dev/null -w '%{http_code}' "$B/tickets")" = "200" ]; then R=tickets
elif [ "$(curl -s -o /dev/null -w '%{http_code}' "$B/tools")" = "200" ]; then R=tools
else echo "ÉCHEC : ni GET /tickets ni GET /tools ne répond 200."; exit 1; fi
L=$(curl -s "$B/$R")
[ "$L" = "[]" ] || { echo "ÉCHEC : avec un fichier DATA_FILE qui n'existe pas encore, GET /$R doit rendre [] ; il rend $L. L'API lit-elle bien le chemin dans DATA_FILE ?"; exit 1; }
if [ "$R" = tickets ]; then
  NEW='{"title":"Contrôle","priority":"normal"}'
  PUTB='{"title":"Contrôle","priority":"high","status":"closed"}'
else
  NEW='{"name":"Contrôle","owner":"verify"}'
  PUTB='{"name":"Contrôle","owner":"verify","available":false}'
fi
C=$(curl -s -o "$T/created.json" -w '%{http_code}' -X POST "$B/$R" -H 'Content-Type: application/json' -d "$NEW")
[ "$C" = "201" ] || { echo "ÉCHEC : POST /$R répond $C ; on attend 201."; exit 1; }
node -e '
const [file, r] = process.argv.slice(1);
const o = JSON.parse(require("fs").readFileSync(file, "utf8"));
if (typeof o.id !== "number") { console.log(`ÉCHEC : POST /${r} doit rendre l objet créé avec un id numérique : ${JSON.stringify(o)}`); process.exit(1); }
if (r === "tickets" && (o.status !== "open" || o.priority !== "normal" || o.title !== "Contrôle")) { console.log(`ÉCHEC : un ticket créé doit avoir son titre, sa priorité et status "open" : ${JSON.stringify(o)}`); process.exit(1); }
if (r === "tools" && (o.available !== true || o.name !== "Contrôle" || o.owner !== "verify")) { console.log(`ÉCHEC : un matériel créé sans available doit valoir available: true : ${JSON.stringify(o)}`); process.exit(1); }
' "$T/created.json" "$R" || exit 1
ID=$(node -p 'JSON.parse(require("fs").readFileSync(process.argv[1],"utf8")).id' "$T/created.json")
[ -s "$T/data.json" ] || { echo "ÉCHEC : après un POST, le fichier DATA_FILE est toujours vide ou absent : l'API doit y écrire ses données."; exit 1; }
curl -s "$B/$R/$ID" | grep -q 'Contrôle' || { echo "ÉCHEC : GET /$R/$ID ne rend pas l'objet créé."; exit 1; }
curl -s "$B/$R" | grep -q 'Contrôle' || { echo "ÉCHEC : GET /$R ne contient pas l'objet créé."; exit 1; }
U=$(curl -s -w ' %{http_code}' -X PUT "$B/$R/$ID" -H 'Content-Type: application/json' -d "$PUTB")
case "$R" in
  tickets) echo "$U" | grep -q '"status":"closed".* 200$' || { echo "ÉCHEC : PUT /$R/$ID doit répondre 200 et l'objet remplacé (status closed) : $U"; exit 1; } ;;
  tools) echo "$U" | grep -q '"available":false.* 200$' || { echo "ÉCHEC : PUT /$R/$ID doit répondre 200 et l'objet remplacé (available false) : $U"; exit 1; } ;;
esac
C=$(curl -s -o /dev/null -w '%{http_code}' -X DELETE "$B/$R/$ID")
[ "$C" = "204" ] || { echo "ÉCHEC : DELETE /$R/$ID répond $C ; on attend 204."; exit 1; }
C=$(curl -s -o /dev/null -w '%{http_code}' "$B/$R/$ID")
[ "$C" = "404" ] || { echo "ÉCHEC : GET /$R/$ID après suppression répond $C ; on attend 404."; exit 1; }
echo "Contrôle 01 réussi : /$R répond aux cinq routes, et les données vont dans DATA_FILE."
