#!/usr/bin/env bash
# Contrôle 03 : l'API autorise le front de http://localhost:3055, et lui seul
# Poids : 1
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
acao() { curl -s -D - -o /dev/null "$@" | tr -d '\r' | grep -i '^access-control-allow-origin:' | cut -d' ' -f2; }
A=$(acao "$B/$R" -H 'Origin: http://localhost:3055')
[ "$A" = "http://localhost:3055" ] || { echo "ÉCHEC : une requête de l'origine http://localhost:3055 doit recevoir Access-Control-Allow-Origin: http://localhost:3055 ; elle reçoit « $A »."; exit 1; }
O=$(acao "$B/$R" -H 'Origin: http://localhost:4000')
[ -z "$O" ] || [ "$O" = "http://localhost:3055" ] || { echo "ÉCHEC : l'origine http://localhost:4000 est autorisée (« $O ») : n'autorisez que celle du front."; exit 1; }
for M in PUT DELETE; do
  PF=$(curl -s -D - -o /dev/null -X OPTIONS "$B/$R/1" -H 'Origin: http://localhost:3055' -H "Access-Control-Request-Method: $M" -H 'Access-Control-Request-Headers: content-type' | tr -d '\r')
  echo "$PF" | head -1 | grep -Eq ' 20[04]' || { echo "ÉCHEC : la pré-vérification OPTIONS d'un $M répond « $(echo "$PF" | head -1) » ; on attend 204."; exit 1; }
  echo "$PF" | grep -i '^access-control-allow-methods:' | grep -q "$M" || { echo "ÉCHEC : la pré-vérification n'autorise pas la méthode $M."; exit 1; }
done
echo "Contrôle 03 réussi : le front de http://localhost:3055 peut lire l'API et y écrire, lui seul."
