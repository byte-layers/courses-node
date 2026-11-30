#!/usr/bin/env bash
# with-fake.sh : lance une commande contre la copie locale de l'API (port 3025), puis arrête la copie
# Usage : bash tools/with-fake.sh <commande> [arguments...]
node "$(dirname "$0")/fake-openlibrary.mjs" 3025 2>/dev/null &
server=$!
trap 'kill $server 2>/dev/null' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null http://127.0.0.1:3025/ && break; sleep 0.3; done
OPENLIBRARY_URL=http://127.0.0.1:3025 "$@"
exit $?
