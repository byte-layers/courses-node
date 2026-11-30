#!/usr/bin/env bash
# Contrôle 02 : les corps invalides sont refusés en 400, les erreurs répondent en JSON
# Poids : 2
D=~/byte-layers/node/api-challenge
P=3056
[ -d "$D/api/node_modules" ] || { echo "ÉCHEC : l'API n'est pas installée dans $D/api : faites d'abord la tâche 1."; exit 1; }
curl -s -m 1 -o /dev/null "http://127.0.0.1:$P/" && { echo "ÉCHEC : le port $P, que le contrôle utilise pour lancer votre API, est déjà pris."; exit 1; }
T=$(mktemp -d)
(cd "$D/api" && PORT=$P DATA_FILE="$T/data.json" exec npm start --silent) > "$T/journal" 2>&1 &
PID=$!
killtree() { for c in $(pgrep -P "$1"); do killtree "$c"; done; kill "$1" 2>/dev/null; }
trap 'killtree $PID; wait $PID 2>/dev/null; rm -rf "$T"' EXIT
for _ in $(seq 1 60); do curl -s -m 1 -o /dev/null "http://127.0.0.1:$P/" && break; sleep 0.25; done
B="http://127.0.0.1:$P"
if [ "$(curl -s -o /dev/null -w '%{http_code}' "$B/tickets")" = "200" ]; then R=tickets
elif [ "$(curl -s -o /dev/null -w '%{http_code}' "$B/tools")" = "200" ]; then R=tools
else echo "ÉCHEC : l'API ne démarre pas, ou ni /tickets ni /tools ne répond : faites d'abord la tâche 1."; exit 1; fi
expect400() {
  local what="$1" method="$2" path="$3" body="$4"
  local code
  code=$(curl -s -o "$T/r.json" -w '%{http_code}' -X "$method" "$B$path" -H 'Content-Type: application/json' -d "$body")
  [ "$code" = "400" ] || { echo "ÉCHEC : $what ($method $path $body) répond $code ; on attend 400."; exit 1; }
  grep -q '"error"' "$T/r.json" || { echo "ÉCHEC : la réponse 400 à $what doit être du JSON avec une clé error : $(head -c 200 "$T/r.json")"; exit 1; }
}
if [ "$R" = tickets ]; then
  expect400 "une priorité inconnue" POST /tickets '{"title":"Contrôle","priority":"urgent"}'
  expect400 "un ticket sans titre" POST /tickets '{"priority":"low"}'
  expect400 "un titre fait d'espaces" POST /tickets '{"title":"   ","priority":"low"}'
  ID=$(curl -s -X POST "$B/tickets" -H 'Content-Type: application/json' -d '{"title":"Contrôle","priority":"low"}' | node -p 'JSON.parse(require("fs").readFileSync(0,"utf8")).id')
  expect400 "un statut inconnu" PUT "/tickets/$ID" '{"title":"Contrôle","priority":"low","status":"pending"}'
else
  expect400 "un nom vide" POST /tools '{"name":"","owner":"verify"}'
  expect400 "un matériel sans propriétaire" POST /tools '{"name":"Scie"}'
  expect400 "available qui n'est pas un booléen" POST /tools '{"name":"Scie","owner":"verify","available":"oui"}'
  ID=$(curl -s -X POST "$B/tools" -H 'Content-Type: application/json' -d '{"name":"Scie","owner":"verify"}' | node -p 'JSON.parse(require("fs").readFileSync(0,"utf8")).id')
  expect400 "un PUT sans propriétaire" PUT "/tools/$ID" '{"name":"Scie","available":true}'
fi
code=$(curl -s -o "$T/r.json" -w '%{http_code}' "$B/$R/999999")
[ "$code" = "404" ] && grep -q '"error"' "$T/r.json" || { echo "ÉCHEC : GET /$R/999999 doit répondre 404 et du JSON avec une clé error (il répond $code)."; exit 1; }
for M in PUT DELETE; do
  if [ "$R" = tickets ]; then BODY='{"title":"Contrôle","priority":"low","status":"open"}'; else BODY='{"name":"Scie","owner":"verify","available":true}'; fi
  code=$(curl -s -o "$T/r.json" -w '%{http_code}' -X $M "$B/$R/999999" -H 'Content-Type: application/json' -d "$BODY")
  [ "$code" = "404" ] && grep -q '"error"' "$T/r.json" || { echo "ÉCHEC : $M /$R/999999, un identifiant inconnu, doit répondre 404 et du JSON avec une clé error (il répond $code)."; exit 1; }
done
H=$(curl -s -D - -o "$T/r.json" -X POST "$B/$R" -H 'Content-Type: application/json' -d '{"oups":}' | tr -d '\r')
echo "$H" | head -1 | grep -q ' 400' || { echo "ÉCHEC : un JSON mal formé doit répondre 400 ; il répond « $(echo "$H" | head -1) »."; exit 1; }
echo "$H" | grep -qi '^content-type: application/json' || { echo "ÉCHEC : un JSON mal formé reçoit une page HTML : ajoutez un gestionnaire d'erreurs qui répond en JSON."; exit 1; }
echo "Contrôle 02 réussi : les corps invalides sont refusés en 400, et les erreurs sont en JSON."
