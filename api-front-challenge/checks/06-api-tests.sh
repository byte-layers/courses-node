#!/usr/bin/env bash
# Contrôle 06 : l'API a au moins trois tests qui passent, sans toucher à ses données
# Poids : 2
D=~/byte-layers/node/api-challenge/api
[ -f "$D/package.json" ] || { echo "ÉCHEC : il n'y a pas de api/package.json : faites d'abord la tâche 1."; exit 1; }
node -e 'const s=require(process.argv[1]).scripts??{}; process.exit(s.test && !/no test specified/.test(s.test) ? 0 : 1)' "$D/package.json" || { echo "ÉCHEC : le package.json de l'API n'a pas de script test."; exit 1; }
B=$(cat "$D"/data/* 2>/dev/null | shasum)
OUT=$(cd "$D" && npm test 2>&1); RC=$?
[ $RC -eq 0 ] || { echo "ÉCHEC : npm test échoue :"; echo "$OUT" | tail -n 15; exit 1; }
N=$(echo "$OUT" | sed -n -e 's/^ℹ pass \([0-9][0-9]*\).*/\1/p' -e 's/^# pass \([0-9][0-9]*\).*/\1/p' -e 's/.*Tests  *\([0-9][0-9]*\) passed.*/\1/p' -e 's/^Tests: *\([0-9][0-9]*\) passed.*/\1/p' | tail -1)
[ "${N:-0}" -ge 3 ] || { echo "ÉCHEC : npm test passe avec ${N:-0} test(s) reconnu(s) ; il en faut au moins 3 (node:test, Vitest ou Jest)."; exit 1; }
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
cat > "$T/mutant.mjs" <<'JS'
// Une API mutante : elle répond 201 au lieu de 400, et 200 au lieu de 404.
import http from 'node:http';
const writeHead = http.ServerResponse.prototype.writeHead;
http.ServerResponse.prototype.writeHead = function (code, ...rest) {
  return writeHead.call(this, code === 400 ? 201 : code === 404 ? 200 : code, ...rest);
};
JS
(cd "$D" && NODE_OPTIONS="--import $T/mutant.mjs" npm test >/dev/null 2>&1) && { echo "ÉCHEC : vos tests passent encore sur une API mutante, qui répond 201 au lieu de 400 et 200 au lieu de 404 : ils ne vérifient ni le refus d'un corps invalide, ni l'identifiant inconnu."; exit 1; }
[ "$B" = "$(cat "$D"/data/* 2>/dev/null | shasum)" ] || { echo "ÉCHEC : les tests ont modifié les données de api/data : donnez-leur un fichier temporaire, par DATA_FILE."; exit 1; }
echo "Contrôle 06 réussi : $N tests passent, sans toucher aux données."
