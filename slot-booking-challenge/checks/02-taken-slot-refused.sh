#!/usr/bin/env bash
# Contrôle 02 : un créneau pris est refusé
# Poids : 2
D=~/byte-layers/node/slots
P=3047
[ -f "$D/server.js" ] || { echo "ÉCHEC : il n'y a pas de server.js dans $D."; exit 1; }
T=$(mktemp -d)
demarrer() {
  (cd "$D" && PORT=$P DATA_FILE="$T/donnees" exec node server.js) > "$T/journal" 2>&1 &
  PID=$!
  for _ in $(seq 1 50); do
    curl -s -o /dev/null "http://127.0.0.1:$P/" && return 0
    sleep 0.1
  done
  echo "ÉCHEC : l'application ne répond pas sur le port $P avec PORT=$P. Son journal :"
  tail -5 "$T/journal"
  exit 1
}
arreter() { kill "$PID" 2>/dev/null; wait "$PID" 2>/dev/null; }
trap 'arreter; rm -rf "$T"' EXIT
reserver() { curl -s -o /dev/null -w "%{http_code}\n" "http://127.0.0.1:$P/reservations" "$@"; }
libre() { curl -s "http://127.0.0.1:$P/creneaux.json" | node -e "let t=\"\";process.stdin.on(\"data\",d=>t+=d).on(\"end\",()=>{const c=JSON.parse(t).find(x=>x.heure===process.argv[1]);console.log(c?String(c.libre):\"absent\")})" "$1"; }
demarrer
C=$(reserver -d creneau=09:30 -d nom=Alice)
case "$C" in 302|303) ;; *) echo "ÉCHEC : la première réservation de 09:30 doit réussir (302 ou 303) ; trouvé : $C."; exit 1 ;; esac
C=$(reserver -d creneau=09:30 -d nom=Bruno)
[ "$C" = 409 ] || { echo "ÉCHEC : réserver un créneau déjà pris doit répondre 409 ; trouvé : $C."; exit 1; }
C=$(reserver -d creneau=10:00)
[ "$C" = 400 ] || { echo "ÉCHEC : une réservation sans nom doit répondre 400 ; trouvé : $C."; exit 1; }
C=$(reserver -d nom=Chloé)
[ "$C" = 400 ] || { echo "ÉCHEC : une réservation sans créneau doit répondre 400 ; trouvé : $C."; exit 1; }
[ "$(libre 10:00)" = true ] || { echo "ÉCHEC : une réservation refusée ne doit rien enregistrer ; 10:00 n'est plus libre."; exit 1; }
echo "Contrôle 02 réussi : un créneau pris est refusé (2 points)."
