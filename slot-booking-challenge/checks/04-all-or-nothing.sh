#!/usr/bin/env bash
# Contrôle 04 : plusieurs créneaux d'un coup, tout ou rien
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
C=$(reserver -d creneau=11:00 -d nom=Alice)
case "$C" in 302|303) ;; *) echo "ÉCHEC : la réservation de 11:00 doit réussir ; trouvé : $C."; exit 1 ;; esac
C=$(reserver -d creneau=10:30 -d creneau=11:00 -d nom=Bruno)
[ "$C" = 409 ] || { echo "ÉCHEC : réserver 10:30 et 11:00 ensemble, alors que 11:00 est pris, doit répondre 409 ; trouvé : $C."; exit 1; }
[ "$(libre 10:30)" = true ] || { echo "ÉCHEC : la demande 10:30 + 11:00 a été refusée, mais 10:30 a quand même été réservé : attendu, tout ou rien."; exit 1; }
C=$(reserver -d creneau=10:30 -d creneau=11:30 -d nom=Bruno)
case "$C" in 302|303) ;; *) echo "ÉCHEC : réserver 10:30 et 11:30, tous deux libres, doit réussir ; trouvé : $C."; exit 1 ;; esac
[ "$(libre 10:30)" = false ] && [ "$(libre 11:30)" = false ] || { echo "ÉCHEC : après la réservation de 10:30 et 11:30, les deux créneaux doivent être pris."; exit 1; }
echo "Contrôle 04 réussi : plusieurs créneaux, tout ou rien (2 points)."
