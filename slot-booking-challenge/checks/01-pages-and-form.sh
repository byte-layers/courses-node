#!/usr/bin/env bash
# Contrôle 01 : les pages, le formulaire, et une réservation qui reste après un redémarrage
# Poids : 3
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
PAGE=$(curl -s -i "http://127.0.0.1:$P/")
echo "$PAGE" | grep -qi '^content-type: text/html' || { echo "ÉCHEC : GET / doit répondre une page HTML (attendu : Content-Type text/html)."; exit 1; }
for h in 09:00 09:30 10:00 10:30 11:00 11:30; do
  echo "$PAGE" | grep -q "$h" || { echo "ÉCHEC : la page d'accueil n'affiche pas le créneau de $h."; exit 1; }
done
echo "$PAGE" | grep -Eqi '<form[^>]*method="?post' || { echo "ÉCHEC : la page d'accueil n'a pas de formulaire en POST."; exit 1; }
N=$(curl -s "http://127.0.0.1:$P/creneaux.json" | node -e 'let t="";process.stdin.on("data",d=>t+=d).on("end",()=>{try{const c=JSON.parse(t);console.log(Array.isArray(c)&&c.every(x=>typeof x.heure==="string"&&x.libre===true)?c.length:"forme")}catch{console.log("illisible")}})')
[ "$N" = 6 ] || { echo "ÉCHEC : /creneaux.json doit rendre six créneaux libres, [{\"heure\": \"09:00\", \"libre\": true}, …] ; trouvé : $N."; exit 1; }
C=$(reserver -d creneau=09:00 -d nom=Alice)
case "$C" in 302|303) ;; *) echo "ÉCHEC : une réservation réussie doit rediriger (302 ou 303) ; trouvé : $C."; exit 1 ;; esac
L=$(curl -s -o /dev/null -w '%{redirect_url}' "http://127.0.0.1:$P/reservations" -d creneau=09:30 -d nom=Alice)
[ "$L" = "http://127.0.0.1:$P/" ] || { echo "ÉCHEC : après une réservation, la redirection doit mener à la page d'accueil, / ; trouvé : $L."; exit 1; }
[ "$(libre 09:00)" = false ] || { echo "ÉCHEC : après la réservation de 09:00, /creneaux.json le dit encore libre."; exit 1; }
[ -s "$T/donnees" ] || { echo "ÉCHEC : rien n'est écrit dans le fichier donné par DATA_FILE ($T/donnees)."; exit 1; }
arreter
demarrer
[ "$(libre 09:00)" = false ] || { echo "ÉCHEC : après un redémarrage, la réservation de 09:00 a disparu."; exit 1; }
echo "Contrôle 01 réussi : pages, formulaire et réservation enregistrée (3 points)."
