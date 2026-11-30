---
title: "Une API et son front, sur un sujet au choix"
description: "Challenge : construire seul une API REST avec Express et le front sans framework qui la consomme, sur un sujet au choix entre des tickets de support et du matériel prêté : CRUD, validation, erreurs en JSON, CORS, états de chargement et d'erreur, tests. Six contrôles démarrent votre API et lisent vos fichiers."
tags:
  - challenge
  - nodejs
  - express
  - api
  - frontend
  - cors
difficulty: intermediate
duration: 180
introTitle: "Le défi"
requires: "0.13.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Construire une API et le front qui la consomme, sur un sujet au choix."
  goal_verbs: [implement, connect, run, test]
  level: intermediate
  profile: [learner, professional]
  knows: ["une API CRUD avec Express : routes, express.json(), codes de réponse", "la validation d'un corps avec zod ou une autre bibliothèque", "CORS côté API", "un front sans framework : fetch, le DOM, les événements, response.ok", "des tests d'API avec node:test ou Vitest", "curl dans un terminal"]
  subject: ["concevoir une ressource REST et ses cinq routes", "valider les corps et répondre les erreurs en JSON", "stocker dans un fichier dont le chemin vient de l'environnement", "autoriser une seule origine avec CORS", "consommer l'API depuis un front servi sur un autre port", "tester l'API sans toucher à ses données"]
  proof: verify
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Ce challenge prouve que vous savez construire **les deux moitiés** d'une application web, seul : une **API REST** avec Express, et le **front** sans framework qui la consomme depuis un autre port. Pas de squelette ni de fichier à compléter : vous choisissez un sujet, et vous partez d'un dossier vide.

## Choisissez votre sujet

Les deux sujets demandent le même travail ; seule la ressource change. Choisissez-en un, et tenez-vous-y : les contrôles reconnaissent votre sujet à la route que votre API expose.

**Sujet A — Tickets de support.** Le service informatique d'une PME note les demandes des salariés. Ressource **`/tickets`** :

| Champ | Règle |
|---|---|
| `id` | un nombre, donné par l'API |
| `title` | une chaîne non vide, et pas faite que d'espaces |
| `priority` | `"low"`, `"normal"` ou `"high"` |
| `status` | `"open"` à la création ; `"open"` ou `"closed"` dans un `PUT` |

Un `POST /tickets` reçoit `{ "title", "priority" }` et rend le ticket avec `"status": "open"`. Un `PUT /tickets/:id` reçoit le ticket complet, `{ "title", "priority", "status" }`.

**Sujet B — Matériel prêté.** Une association de quartier prête des outils entre voisins. Ressource **`/tools`** :

| Champ | Règle |
|---|---|
| `id` | un nombre, donné par l'API |
| `name` | une chaîne non vide, et pas faite que d'espaces |
| `owner` | une chaîne non vide |
| `available` | un booléen ; `true` s'il est absent à la création |

Un `POST /tools` reçoit `{ "name", "owner" }`, et éventuellement `available`. Un `PUT /tools/:id` reçoit l'objet complet, `{ "name", "owner", "available" }`.

> ⚖️ **Un `PUT` complet pour un seul champ.** Clore un ticket ou prêter un outil ne change qu'un champ ; le sujet demande pourtant un `PUT` de l'objet entier. C'est le plus simple à valider (un seul schéma, tout est obligatoire) et à rejouer : envoyer deux fois le même `PUT` donne le même résultat. Un `PATCH` partiel économise des octets mais demande un second schéma, où tout est facultatif, et une règle pour fusionner. Dans les deux cas, un identifiant inconnu répond `404` : un `PUT` sur un ticket supprimé ne doit pas le recréer en silence.

Voici une page réussie pour chacun des sujets, servie sur le port 3055 et branchée sur l'API du port 3054 : un formulaire de création, la liste, et sur chaque ligne une action qui modifie (clore un ticket, prêter ou rendre un outil) et une qui supprime.

```gallery
- src: assets/example-tickets.png
  caption: "Sujet A : un ticket ajouté par le formulaire, deux tickets clos, chacun avec son bouton Supprimer."
- src: assets/example-tools.png
  caption: "Sujet B : le matériel, son propriétaire et sa disponibilité, avec Prêter / rendre et Supprimer sur chaque ligne."
```

## Ce qu'on attend, et ce qu'on n'attend pas

On attend une API qui répond aux cinq routes de sa ressource avec les bons codes, qui refuse un corps invalide en `400` et répond toutes ses erreurs en **JSON**, qui n'ouvre CORS qu'à son front, et qui a des tests ; et un front qui montre la liste, ses états de chargement et d'erreur, et sait créer, modifier et supprimer.

On n'attend **pas** de base de données (un fichier JSON suffit), ni d'authentification, ni de framework front, ni de mise en forme soignée. Les bibliothèques côté API sont libres : zod ou une autre pour la validation, node:test, Vitest ou Jest pour les tests. NestJS convient aussi, s'il respecte le contrat ci-dessous.

Chaque tâche donne des critères, et un bouton lance le **contrôle** correspondant. Les contrôles 01 à 03 et 06 **démarrent votre API eux-mêmes**, sur le port 3056 et avec un fichier de données temporaire, l'interrogent, puis l'arrêtent : ils ne touchent pas à vos données. Les contrôles 04 et 05 **exécutent** la page dans un navigateur simulé (la bibliothèque jsdom, installée le temps du contrôle dans un dossier temporaire), contre votre API lancée de la même façon : ils chargent la liste, remplissent le formulaire, cliquent les boutons, et regardent ce que la page affiche et ce que l'API reçoit. Ce navigateur simulé n'applique pas CORS : essayez aussi la page dans un vrai navigateur, console ouverte. Le contrôle 06 lance vos tests deux fois : sur votre API, où ils doivent passer, puis sur une API **mutante**, qui répond `201` au lieu de `400` et `200` au lieu de `404`, où ils doivent échouer. Répondez d'abord **sans indice**. Les **indices** se dévoilent un par un, et orientent sans donner le code ; la **solution** (une version de référence, à copier) reste le dernier recours.

## Avant de commencer

- **Ce qu'il faut savoir** : écrire une API REST avec Express (routes, validation, gestionnaire d'erreurs, CORS, tests), ce que fait pas à pas le lab [Une API CRUD avec Express, brique par brique](https://byte-layers.com/fr/labs/express-api-lab) ; écrire une page qui appelle une API avec `fetch` et montre ses états, ce que fait le lab [Un front sans framework pour l'API des emprunts](https://byte-layers.com/fr/labs/vanilla-front-lab) ; et pourquoi le navigateur bloque une réponse d'une autre origine, qu'explique le bit [CORS : une page qui appelle une API d'une autre origine](https://byte-layers.com/fr/bits/cors).
- **Ce qu'il faut avoir** : **Node.js 24 (LTS)** et npm, `curl`, un navigateur avec ses outils de développement, et les ports 3054, 3055 et 3056 libres.
- **Votre dossier de travail** : `~/byte-layers/node/api-challenge`, avec deux sous-dossiers : **`api`** (un projet npm) et **`front`** (des fichiers statiques). Les contrôles n'inspectent que ce dossier.
- **Le contrat de l'API**, que les contrôles supposent :
  - `npm start`, lancé dans `api`, démarre l'API sur le port de la variable `PORT`, **3054** par défaut ;
  - l'API range ses données dans un fichier JSON dont le chemin vient de la variable **`DATA_FILE`** (un chemin par défaut sinon, par exemple `data/tickets.json`) ; un fichier absent vaut une liste vide.
  - Pourquoi ces deux variables : les contrôles lancent **leur propre copie** de votre API, sur le port 3056 et avec un fichier temporaire, sans toucher à vos données ni à votre serveur du port 3054. C'est ce que fait un test d'intégration en CI.
- **Le front** est servi sur le port **3055**, par exemple avec `npx -y serve@14.2.8 -l 3055 front`, et appelle l'API sur `http://localhost:3054`.
- **L'ordre compte** : chaque tâche s'appuie sur la précédente.

# Tâche 1 : les cinq routes de la ressource

## Une API qui stocke dans DATA_FILE

<!-- goal: implement, run -->

Créez le projet `api`, avec Express, et les cinq routes de votre ressource : la liste, la lecture d'un élément, la création, le remplacement, la suppression. Les données vont dans le fichier désigné par `DATA_FILE`.

**Critères :**

1. `npm start` démarre l'API sur le port `PORT` ; avec un `DATA_FILE` qui n'existe pas encore, `GET` sur la ressource rend `[]`.
2. `POST` crée l'élément et répond `201` avec l'élément créé : un `id` numérique, et `"status": "open"` pour un ticket, ou `"available": true` pour un outil créé sans ce champ. Le fichier `DATA_FILE` est écrit.
3. `GET /…/:id` rend l'élément ; `PUT /…/:id` le remplace et répond `200` avec l'élément remplacé ; `DELETE /…/:id` répond `204` ; ensuite, `GET /…/:id` répond `404`.

Essayez chaque route avec curl avant de lancer le contrôle.

```hint
Séparez les rôles : un module qui lit et écrit le fichier (un **repository**, qui prend son chemin dans `process.env.DATA_FILE`), un routeur Express qui l'appelle, et un fichier qui met l'application en écoute. Le lab [Une API CRUD avec Express, brique par brique](https://byte-layers.com/fr/labs/express-api-lab) suit ce découpage pour des emprunts, à ses étapes 02 et 03.
```

```hint
Le port se lit dans l'environnement, avec 3054 par défaut, dans le fichier qui appelle `app.listen`. `npm start` lance le script `start` du `package.json` : c'est là que vous dites quel fichier Node exécute.
```

```verify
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
```

````solution
La solution de référence de cette tâche, à copier dans votre dossier ; elle **remplace** vos fichiers de même nom. Réglez `SUBJECT` sur `tickets` ou sur `tools` :

```bash
SUBJECT=tickets
mkdir -p ~/byte-layers/node && { [ -d ~/byte-layers/node/courses-node ] || git clone --depth 1 https://github.com/byte-layers/courses-node.git ~/byte-layers/node/courses-node; } && mkdir -p ~/byte-layers/node/api-challenge && cp -R ~/byte-layers/node/courses-node/api-front-challenge/kit/solutions/$SUBJECT/01/. ~/byte-layers/node/api-challenge/ && cd ~/byte-layers/node/api-challenge/api && npm install
```

Lisez ensuite `api/src/app.js` et `api/src/store.js` : la ressource, les cinq routes, et la lecture de `DATA_FILE`.
````

# Tâche 2 : refuser ce qui est invalide

## Validation et erreurs en JSON

<!-- goal: implement -->

Votre API accepte encore n'importe quel corps. Faites-la refuser ce qui ne respecte pas les règles du sujet, et répondre **toutes** ses erreurs en JSON.

**Critères :**

4. Un corps invalide reçoit `400` et un JSON avec une clé `error` (et, si vous voulez, le détail par champ). Sujet A : une priorité inconnue (`"urgent"`), un titre absent ou fait d'espaces, un statut inconnu dans un `PUT`. Sujet B : un nom vide, un propriétaire absent, `available` qui n'est pas un booléen, un `PUT` incomplet.
5. Un identifiant inconnu reçoit `404` et un JSON avec une clé `error`, en `GET`, en `PUT` et en `DELETE`.
6. Un JSON mal formé reçoit `400`, en JSON, pas la page HTML d'Express.

```hint
Un schéma par forme de corps : un pour la création, un pour le `PUT`. Une liste de valeurs permises se décrit par une **énumération** (cherchez `enum` dans la documentation de zod). Un middleware qui valide `req.body` avant la route évite de répéter le test dans chaque route ; l'étape 04 du lab [Une API CRUD avec Express, brique par brique](https://byte-layers.com/fr/labs/express-api-lab) en écrit un.
```

```hint
Un JSON mal formé n'atteint jamais vos routes : `express.json()` lève une erreur, avec `err.status` à 400, qui va au **gestionnaire d'erreurs** d'Express, un middleware à quatre paramètres placé en dernier. L'étape 04 du lab [Une API CRUD avec Express, brique par brique](https://byte-layers.com/fr/labs/express-api-lab) en écrit un.
```

```verify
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
```

````solution
La solution de référence de cette tâche ajoute zod, `api/src/schemas.js` et le gestionnaire d'erreurs. Réglez `SUBJECT` comme à la tâche 1 :

```bash
SUBJECT=tickets
cp -R ~/byte-layers/node/courses-node/api-front-challenge/kit/solutions/$SUBJECT/02/. ~/byte-layers/node/api-challenge/ && cd ~/byte-layers/node/api-challenge/api && npm install
```
````

# Tâche 3 : ouvrir l'API à son front, et à lui seul

## CORS

<!-- goal: connect -->

Le front sera servi sur `http://localhost:3055`, une autre origine que l'API. Autorisez cette origine-là, et aucune autre.

**Critères :**

7. Une requête qui vient de l'origine `http://localhost:3055` reçoit `Access-Control-Allow-Origin: http://localhost:3055` ; une autre origine, par exemple `http://localhost:4000`, ne reçoit pas d'autorisation.
8. La pré-vérification `OPTIONS` d'un `PUT` et d'un `DELETE`, avec l'en-tête `content-type`, répond `204` et autorise la méthode.

```hint
Le paquet `cors` et son option `origin`, à l'étape 05 du lab [Une API CRUD avec Express, brique par brique](https://byte-layers.com/fr/labs/express-api-lab) ; le mécanisme, dans le bit [CORS : une page qui appelle une API d'une autre origine](https://byte-layers.com/fr/bits/cors).
```

```verify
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
```

````solution
La solution de référence de cette tâche ajoute le paquet `cors`, réglé sur la seule origine du front :

```bash
SUBJECT=tickets
cp -R ~/byte-layers/node/courses-node/api-front-challenge/kit/solutions/$SUBJECT/03/. ~/byte-layers/node/api-challenge/ && cd ~/byte-layers/node/api-challenge/api && npm install
```
````

# Tâche 4 : un front qui montre la liste

## La liste, le chargement et les erreurs

<!-- goal: implement, connect -->

Créez le dossier `front`, avec `index.html` et `app.js`, servi sur le port 3055. La page affiche la liste lue depuis l'API, et dit ce qui se passe : un message pendant le chargement, un message clair si l'API est arrêtée ou répond une erreur.

**Critères :**

9. `index.html` charge `app.js` avec `<script src="app.js">`, et contient une zone d'état (`role="status"` ou `aria-live`) pour les messages.
10. `app.js` appelle l'API sur `http://localhost:3054` et affiche chaque élément renvoyé (son titre ou son nom), construit avec `createElement` et `textContent`.
11. Pendant le chargement, la zone d'état affiche un message. Si l'API répond une erreur, par exemple `500` avec `{ "error": "…" }`, la zone d'état affiche ce message, et aucun élément (`fetch` ne lève pas d'erreur pour un `400` ou un `500` : testez `response.ok`). Si l'API est arrêtée, la zone d'état le dit.

Essayez dans le navigateur : la liste s'affiche ; arrêtez l'API et rechargez : le message d'erreur apparaît.

```hint
Deux fonctions séparent le travail : l'une va chercher les données, l'autre reconstruit la liste à partir d'elles. Une seule fonction d'appel teste `response.ok` et lève une erreur avec le message de l'API ; l'appelant l'attrape et l'écrit dans la zone d'état. Le lab [Un front sans framework pour l'API des emprunts](https://byte-layers.com/fr/labs/vanilla-front-lab) les écrit à ses étapes 02 et 03.
```

```hint
Si la console affiche une erreur CORS, relisez la tâche 3 : l'origine autorisée doit être exactement `http://localhost:3055`, sans barre finale.
```

```verify
# Contrôle 04 : le front charge la liste depuis l'API, et montre chargement et erreurs
# Poids : 1
# Le contrôle exécute la page dans un navigateur simulé (jsdom, installé dans un dossier temporaire),
# contre votre API lancée sur le port 3056 avec un fichier de données temporaire.
D=~/byte-layers/node/api-challenge
P=3056
[ -f "$D/front/index.html" ] || { echo "ÉCHEC : il n'y a pas de front/index.html dans $D."; exit 1; }
[ -f "$D/front/app.js" ] || { echo "ÉCHEC : il n'y a pas de front/app.js."; exit 1; }
E=$(node --check "$D/front/app.js" 2>&1) || { echo "ÉCHEC : front/app.js contient une erreur de syntaxe :"; echo "$E" | grep -m1 Error; exit 1; }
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
(cd "$T" && npm init -y >/dev/null && npm install jsdom@31.0.1 --no-audit --no-fund --loglevel=error >/dev/null 2>&1) || { echo "ÉCHEC : le contrôle n'a pas pu installer jsdom, qui simule la page : npm a-t-il accès au réseau ?"; exit 1; }
cat > "$T/check.mjs" <<'JS'
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { JSDOM, VirtualConsole } = createRequire(import.meta.url)('jsdom');
const [mode, dir, REAL, R] = process.argv.slice(2);
const DECLARED = 'http://localhost:3054';
const fail = (m) => { console.log('ÉCHEC : ' + m); process.exit(1); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function until(test, ms = 3000) {
  const end = Date.now() + ms;
  while (Date.now() < end) { if (await test()) return true; await sleep(25); }
  return Boolean(await test());
}
const api = (path, init) => fetch(REAL + path, init);
const seed = R === 'tickets'
  ? [{ title: 'Imprimante bloquée', priority: 'high' }, { title: 'VPN très lent', priority: 'low' }]
  : [{ name: 'Perceuse à percussion', owner: 'Nadia' }, { name: 'Échelle télescopique', owner: 'Paul' }];
const label = (item) => item.title ?? item.name;
for (const item of seed) {
  const res = await api(`/${R}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(item) });
  if (res.status !== 201) fail(`l'API ne crée pas les éléments de départ du contrôle (POST /${R} répond ${res.status}) : faites d'abord les tâches 1 et 2.`);
}
const html = readFileSync(dir + '/index.html', 'utf8');
if (!/<script\b[^>]*\bsrc=["']?\.?\/?app\.js["']?/i.test(html)) fail('index.html ne charge pas app.js avec <script src="app.js">.');
const page = html.replace(/<script\b[^>]*\bsrc=["']?\.?\/?app\.js["']?[^>]*>\s*<\/script>/i, '');
const code = readFileSync(dir + '/app.js', 'utf8');
const jsonAnswer = (status, body) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });

async function open(override) {
  const requests = [], answers = [], errors = [];
  const vc = new VirtualConsole();
  vc.on('jsdomError', (e) => errors.push(e.message));
  const w = new JSDOM(page, { url: 'http://localhost:3055/', runScripts: 'outside-only', pretendToBeVisual: true, virtualConsole: vc }).window;
  w.fetch = async (url, options = {}) => {
    const href = String(url);
    const method = (options.method ?? 'GET').toUpperCase();
    const headers = new Headers(options.headers ?? {});
    const request = { method, href, path: href.replace(DECLARED, ''), headers, body: options.body };
    requests.push(request);
    if (!href.startsWith(DECLARED + '/')) { errors.push(`le front appelle ${href}, et non l'API sur ${DECLARED}`); throw new TypeError('Failed to fetch'); }
    const res = (override && (await override(request))) || (await fetch(REAL + request.path, { method, headers, body: options.body }));
    answers.push({ request, status: res.status, text: await res.clone().text() });
    return res;
  };
  w.confirm = () => true;
  w.alert = () => {};
  try { w.eval(code); } catch (e) { errors.push(e.message); }
  w.document.dispatchEvent(new w.Event('DOMContentLoaded'));
  w.dispatchEvent(new w.Event('load'));
  const d = w.document;
  const zone = () => d.querySelector('[role="status"], [aria-live]');
  if (!zone()) fail('index.html n\'a pas de zone d\'état (role="status" ou aria-live) pour le chargement et les erreurs.');
  const text = () => d.body.textContent;
  const why = () => (errors.length ? ` Erreur dans la page : ${errors[0]}` : '');
  return { w, d, requests, answers, errors, zone, text, why };
}
function holder(p, name) {
  const walker = p.d.createTreeWalker(p.d.body, p.w.NodeFilter.SHOW_TEXT);
  let node;
  while ((node = walker.nextNode())) {
    if (!node.textContent.includes(name) || node.parentElement.closest('form, [role="status"], [aria-live]')) continue;
    let el = node.parentElement;
    while (el && el !== p.d.body && !el.querySelector('button, input[type="checkbox"]')) el = el.parentElement;
    if (el && el !== p.d.body) return el;
  }
  return null;
}

async function list() {
  const slow = await open(async (r) => (r.method === 'GET' ? (await sleep(600), null) : null));
  await sleep(150);
  if (!slow.zone().textContent.trim()) fail(`pendant le chargement, la zone d'état est vide : affichez un message.${slow.why()}`);
  if (!(await until(() => seed.every((i) => slow.text().includes(label(i)))))) fail(`la page n'affiche pas les éléments renvoyés par GET /${R} (« ${label(seed[0])} », « ${label(seed[1])} »).${slow.why()}`);
  const broken = await open((r) => (r.method === 'GET' ? jsonAnswer(500, { error: 'Panne simulée par le contrôle' }) : null));
  if (!(await until(() => broken.zone().textContent.includes('Panne simulée par le contrôle')))) fail(`quand l'API répond 500 avec { "error": "Panne simulée par le contrôle" }, la zone d'état devrait afficher ce message ; elle affiche « ${broken.zone().textContent.trim()} ». Testez-vous response.ok ?${broken.why()}`);
  if (seed.some((i) => broken.text().includes(label(i)))) fail('quand l\'API répond une erreur, la page affiche quand même des éléments.');
  const down = await open(() => { throw new TypeError('Failed to fetch'); });
  await sleep(300);
  if (!(await until(() => down.zone().textContent.trim()))) fail(`quand l'API est arrêtée, la zone d'état reste vide : attrapez l'erreur et affichez-la.${down.why()}`);
}

async function actions() {
  const p = await open();
  if (!(await until(() => seed.every((i) => p.text().includes(label(i)))))) fail(`la page n'affiche pas la liste : faites d'abord la tâche 4.${p.why()}`);
  const form = p.d.querySelector('form');
  if (!form) fail('la page n\'a pas de formulaire de création.');
  const fields = [...form.querySelectorAll('input:not([type]), input[type="text"], input[type="search"], textarea')];
  const name = `Contrôle ${Date.now()}`;
  const fill = (empty) => {
    for (const f of fields) f.value = empty ? '' : (['title', 'name'].includes(f.name) || f === fields[0] ? name : 'verify');
    const event = new p.w.Event('submit', { bubbles: true, cancelable: true });
    form.dispatchEvent(event);
    return event;
  };
  if (!fill(false).defaultPrevented) fail('l\'envoi du formulaire n\'appelle pas preventDefault() : la page se rechargerait.');
  if (!(await until(() => p.requests.some((r) => r.method === 'POST' && r.path === `/${R}`)))) fail(`le formulaire n'envoie pas de POST /${R}.${p.why()}`);
  const post = p.requests.find((r) => r.method === 'POST');
  if (!(post.headers.get('content-type') ?? '').includes('application/json')) fail("le POST n'a pas l'en-tête Content-Type: application/json.");
  try { JSON.parse(post.body); } catch { fail('le corps du POST n\'est pas du JSON : utilisez JSON.stringify.'); }
  if (!(await until(() => holder(p, name)))) fail(`après l'ajout, la page n'affiche pas « ${name} » sur une ligne qui a ses boutons.${p.why()}`);
  const created = (await (await api(`/${R}`)).json()).find((i) => label(i) === name);
  if (!created) fail("l'API n'a pas enregistré l'élément envoyé.");
  const seen = p.answers.length;
  fill(true);
  if (!(await until(() => p.answers.slice(seen).some((a) => a.status === 400)))) fail(`un formulaire vide n'atteint pas l'API, ou l'API ne le refuse pas en 400.${p.why()}`);
  const refusal = p.answers.slice(seen).find((a) => a.status === 400);
  const words = [];
  JSON.parse(refusal.text, (k, v) => { if (typeof v === 'string' && v.length >= 3) words.push(v); return v; });
  if (!(await until(() => words.some((s) => p.zone().textContent.includes(s))))) fail(`quand l'API refuse le formulaire (400 ${refusal.text.slice(0, 120)}), la zone d'état devrait afficher son message ; elle affiche « ${p.zone().textContent.trim()} ».`);
  const row = holder(p, name);
  const modify = [...row.querySelectorAll('button, input[type="checkbox"]')].find((b) => !/supprim/i.test(b.textContent));
  if (!modify) fail(`la ligne de « ${name} » n'a pas d'action qui modifie (un bouton autre que Supprimer, ou une case à cocher).`);
  modify.click();
  if (!(await until(() => p.requests.some((r) => r.method === 'PUT' && r.path === `/${R}/${created.id}`)))) fail(`l'action de modification n'envoie pas de PUT /${R}/${created.id}.${p.why()}`);
  const put = p.requests.find((r) => r.method === 'PUT');
  let body;
  try { body = JSON.parse(put.body); } catch { fail('le corps du PUT n\'est pas du JSON.'); }
  if (label(body) !== name || (R === 'tickets' ? !body.priority : !body.owner)) fail(`le PUT doit envoyer l'élément complet : ${put.body}`);
  let after;
  const changed = await until(async () => { after = await (await api(`/${R}/${created.id}`)).json(); return R === 'tickets' ? after.status === 'closed' : after.available === false; });
  if (!changed) fail(`après le PUT, l'élément devrait être ${R === 'tickets' ? 'clos (status: closed)' : 'prêté (available: false)'} : ${JSON.stringify(after)}`);
  const del = [...(holder(p, name)?.querySelectorAll('button') ?? [])].find((b) => /supprim/i.test(b.textContent));
  if (!del) fail(`la ligne de « ${name} » n'a pas de bouton Supprimer.`);
  del.click();
  if (!(await until(() => p.requests.some((r) => r.method === 'DELETE' && r.path === `/${R}/${created.id}`)))) fail(`le bouton Supprimer n'envoie pas de DELETE /${R}/${created.id}.${p.why()}`);
  if (!(await until(() => !p.text().includes(name)))) fail(`après la suppression, « ${name} » est encore affiché.`);
  if (!(await until(async () => (await api(`/${R}/${created.id}`)).status === 404))) fail("l'API a encore l'élément supprimé.");
}

await (mode === 'list' ? list() : actions());
JS
node "$T/check.mjs" list "$D/front" "$B" "$R" || exit 1
echo "Contrôle 04 réussi : la page affiche la liste, son chargement et les erreurs de l'API."
```

````solution
La solution de référence de cette tâche ajoute le dossier `front` : la page, sa feuille de style, et un `app.js` qui lit la liste. Servez-le ensuite avec `npx -y serve@14.2.8 -l 3055 front`, depuis `~/byte-layers/node/api-challenge` :

```bash
SUBJECT=tickets
cp -R ~/byte-layers/node/courses-node/api-front-challenge/kit/solutions/$SUBJECT/04/. ~/byte-layers/node/api-challenge/
```
````

# Tâche 5 : créer, modifier, supprimer depuis le front

## Les trois écritures

<!-- goal: implement, connect -->

Ajoutez à la page un formulaire de création, et sur chaque ligne une action qui modifie (sujet A : clore le ticket ; sujet B : prêter ou rendre l'outil) et une qui supprime. Un refus de l'API s'affiche dans la zone d'état, avec son message.

**Critères :**

12. Un formulaire, écouté sur `submit` avec `preventDefault()`, envoie un `POST` ; ses champs portent le nom des champs de l'API (`name="title"`, ou `name="name"` et `name="owner"`). L'élément créé apparaît dans la liste. Un envoi refusé par l'API (`400`) affiche son message dans la zone d'état.
13. Chaque élément affiché a, sur sa ligne, une action qui modifie (un bouton, ou une case à cocher) et un bouton **Supprimer**. L'action envoie un `PUT` de l'élément complet (sujet A : `status` à `"closed"` ; sujet B : `available` inversé) ; **Supprimer** envoie un `DELETE`, et la ligne disparaît.
14. Les corps sont envoyés en JSON : `JSON.stringify` et l'en-tête `Content-Type: application/json`.

Essayez chaque action dans le navigateur, et l'envoi d'un formulaire vide : la zone d'état doit afficher le refus de l'API. Dans l'onglet Réseau, chaque `POST`, `PUT` et `DELETE` est précédé de sa pré-vérification.

```hint
Pour un `PUT` complet, partez de l'élément affiché, que vous avez déjà, et ne changez qu'un champ. Après chaque réponse réussie, mettez à jour vos données puis reconstruisez la liste. Le lab [Un front sans framework pour l'API des emprunts](https://byte-layers.com/fr/labs/vanilla-front-lab) écrit le formulaire à son étape 04, le `PUT` et le `DELETE` à son étape 05.
```

```verify
# Contrôle 05 : le front crée, modifie et supprime, en JSON
# Poids : 2
# Le contrôle exécute la page dans un navigateur simulé (jsdom, installé dans un dossier temporaire),
# contre votre API lancée sur le port 3056 avec un fichier de données temporaire.
D=~/byte-layers/node/api-challenge
P=3056
[ -f "$D/front/index.html" ] || { echo "ÉCHEC : il n'y a pas de front/index.html dans $D."; exit 1; }
[ -f "$D/front/app.js" ] || { echo "ÉCHEC : il n'y a pas de front/app.js."; exit 1; }
E=$(node --check "$D/front/app.js" 2>&1) || { echo "ÉCHEC : front/app.js contient une erreur de syntaxe :"; echo "$E" | grep -m1 Error; exit 1; }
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
(cd "$T" && npm init -y >/dev/null && npm install jsdom@31.0.1 --no-audit --no-fund --loglevel=error >/dev/null 2>&1) || { echo "ÉCHEC : le contrôle n'a pas pu installer jsdom, qui simule la page : npm a-t-il accès au réseau ?"; exit 1; }
cat > "$T/check.mjs" <<'JS'
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { JSDOM, VirtualConsole } = createRequire(import.meta.url)('jsdom');
const [mode, dir, REAL, R] = process.argv.slice(2);
const DECLARED = 'http://localhost:3054';
const fail = (m) => { console.log('ÉCHEC : ' + m); process.exit(1); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function until(test, ms = 3000) {
  const end = Date.now() + ms;
  while (Date.now() < end) { if (await test()) return true; await sleep(25); }
  return Boolean(await test());
}
const api = (path, init) => fetch(REAL + path, init);
const seed = R === 'tickets'
  ? [{ title: 'Imprimante bloquée', priority: 'high' }, { title: 'VPN très lent', priority: 'low' }]
  : [{ name: 'Perceuse à percussion', owner: 'Nadia' }, { name: 'Échelle télescopique', owner: 'Paul' }];
const label = (item) => item.title ?? item.name;
for (const item of seed) {
  const res = await api(`/${R}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(item) });
  if (res.status !== 201) fail(`l'API ne crée pas les éléments de départ du contrôle (POST /${R} répond ${res.status}) : faites d'abord les tâches 1 et 2.`);
}
const html = readFileSync(dir + '/index.html', 'utf8');
if (!/<script\b[^>]*\bsrc=["']?\.?\/?app\.js["']?/i.test(html)) fail('index.html ne charge pas app.js avec <script src="app.js">.');
const page = html.replace(/<script\b[^>]*\bsrc=["']?\.?\/?app\.js["']?[^>]*>\s*<\/script>/i, '');
const code = readFileSync(dir + '/app.js', 'utf8');
const jsonAnswer = (status, body) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });

async function open(override) {
  const requests = [], answers = [], errors = [];
  const vc = new VirtualConsole();
  vc.on('jsdomError', (e) => errors.push(e.message));
  const w = new JSDOM(page, { url: 'http://localhost:3055/', runScripts: 'outside-only', pretendToBeVisual: true, virtualConsole: vc }).window;
  w.fetch = async (url, options = {}) => {
    const href = String(url);
    const method = (options.method ?? 'GET').toUpperCase();
    const headers = new Headers(options.headers ?? {});
    const request = { method, href, path: href.replace(DECLARED, ''), headers, body: options.body };
    requests.push(request);
    if (!href.startsWith(DECLARED + '/')) { errors.push(`le front appelle ${href}, et non l'API sur ${DECLARED}`); throw new TypeError('Failed to fetch'); }
    const res = (override && (await override(request))) || (await fetch(REAL + request.path, { method, headers, body: options.body }));
    answers.push({ request, status: res.status, text: await res.clone().text() });
    return res;
  };
  w.confirm = () => true;
  w.alert = () => {};
  try { w.eval(code); } catch (e) { errors.push(e.message); }
  w.document.dispatchEvent(new w.Event('DOMContentLoaded'));
  w.dispatchEvent(new w.Event('load'));
  const d = w.document;
  const zone = () => d.querySelector('[role="status"], [aria-live]');
  if (!zone()) fail('index.html n\'a pas de zone d\'état (role="status" ou aria-live) pour le chargement et les erreurs.');
  const text = () => d.body.textContent;
  const why = () => (errors.length ? ` Erreur dans la page : ${errors[0]}` : '');
  return { w, d, requests, answers, errors, zone, text, why };
}
function holder(p, name) {
  const walker = p.d.createTreeWalker(p.d.body, p.w.NodeFilter.SHOW_TEXT);
  let node;
  while ((node = walker.nextNode())) {
    if (!node.textContent.includes(name) || node.parentElement.closest('form, [role="status"], [aria-live]')) continue;
    let el = node.parentElement;
    while (el && el !== p.d.body && !el.querySelector('button, input[type="checkbox"]')) el = el.parentElement;
    if (el && el !== p.d.body) return el;
  }
  return null;
}

async function list() {
  const slow = await open(async (r) => (r.method === 'GET' ? (await sleep(600), null) : null));
  await sleep(150);
  if (!slow.zone().textContent.trim()) fail(`pendant le chargement, la zone d'état est vide : affichez un message.${slow.why()}`);
  if (!(await until(() => seed.every((i) => slow.text().includes(label(i)))))) fail(`la page n'affiche pas les éléments renvoyés par GET /${R} (« ${label(seed[0])} », « ${label(seed[1])} »).${slow.why()}`);
  const broken = await open((r) => (r.method === 'GET' ? jsonAnswer(500, { error: 'Panne simulée par le contrôle' }) : null));
  if (!(await until(() => broken.zone().textContent.includes('Panne simulée par le contrôle')))) fail(`quand l'API répond 500 avec { "error": "Panne simulée par le contrôle" }, la zone d'état devrait afficher ce message ; elle affiche « ${broken.zone().textContent.trim()} ». Testez-vous response.ok ?${broken.why()}`);
  if (seed.some((i) => broken.text().includes(label(i)))) fail('quand l\'API répond une erreur, la page affiche quand même des éléments.');
  const down = await open(() => { throw new TypeError('Failed to fetch'); });
  await sleep(300);
  if (!(await until(() => down.zone().textContent.trim()))) fail(`quand l'API est arrêtée, la zone d'état reste vide : attrapez l'erreur et affichez-la.${down.why()}`);
}

async function actions() {
  const p = await open();
  if (!(await until(() => seed.every((i) => p.text().includes(label(i)))))) fail(`la page n'affiche pas la liste : faites d'abord la tâche 4.${p.why()}`);
  const form = p.d.querySelector('form');
  if (!form) fail('la page n\'a pas de formulaire de création.');
  const fields = [...form.querySelectorAll('input:not([type]), input[type="text"], input[type="search"], textarea')];
  const name = `Contrôle ${Date.now()}`;
  const fill = (empty) => {
    for (const f of fields) f.value = empty ? '' : (['title', 'name'].includes(f.name) || f === fields[0] ? name : 'verify');
    const event = new p.w.Event('submit', { bubbles: true, cancelable: true });
    form.dispatchEvent(event);
    return event;
  };
  if (!fill(false).defaultPrevented) fail('l\'envoi du formulaire n\'appelle pas preventDefault() : la page se rechargerait.');
  if (!(await until(() => p.requests.some((r) => r.method === 'POST' && r.path === `/${R}`)))) fail(`le formulaire n'envoie pas de POST /${R}.${p.why()}`);
  const post = p.requests.find((r) => r.method === 'POST');
  if (!(post.headers.get('content-type') ?? '').includes('application/json')) fail("le POST n'a pas l'en-tête Content-Type: application/json.");
  try { JSON.parse(post.body); } catch { fail('le corps du POST n\'est pas du JSON : utilisez JSON.stringify.'); }
  if (!(await until(() => holder(p, name)))) fail(`après l'ajout, la page n'affiche pas « ${name} » sur une ligne qui a ses boutons.${p.why()}`);
  const created = (await (await api(`/${R}`)).json()).find((i) => label(i) === name);
  if (!created) fail("l'API n'a pas enregistré l'élément envoyé.");
  const seen = p.answers.length;
  fill(true);
  if (!(await until(() => p.answers.slice(seen).some((a) => a.status === 400)))) fail(`un formulaire vide n'atteint pas l'API, ou l'API ne le refuse pas en 400.${p.why()}`);
  const refusal = p.answers.slice(seen).find((a) => a.status === 400);
  const words = [];
  JSON.parse(refusal.text, (k, v) => { if (typeof v === 'string' && v.length >= 3) words.push(v); return v; });
  if (!(await until(() => words.some((s) => p.zone().textContent.includes(s))))) fail(`quand l'API refuse le formulaire (400 ${refusal.text.slice(0, 120)}), la zone d'état devrait afficher son message ; elle affiche « ${p.zone().textContent.trim()} ».`);
  const row = holder(p, name);
  const modify = [...row.querySelectorAll('button, input[type="checkbox"]')].find((b) => !/supprim/i.test(b.textContent));
  if (!modify) fail(`la ligne de « ${name} » n'a pas d'action qui modifie (un bouton autre que Supprimer, ou une case à cocher).`);
  modify.click();
  if (!(await until(() => p.requests.some((r) => r.method === 'PUT' && r.path === `/${R}/${created.id}`)))) fail(`l'action de modification n'envoie pas de PUT /${R}/${created.id}.${p.why()}`);
  const put = p.requests.find((r) => r.method === 'PUT');
  let body;
  try { body = JSON.parse(put.body); } catch { fail('le corps du PUT n\'est pas du JSON.'); }
  if (label(body) !== name || (R === 'tickets' ? !body.priority : !body.owner)) fail(`le PUT doit envoyer l'élément complet : ${put.body}`);
  let after;
  const changed = await until(async () => { after = await (await api(`/${R}/${created.id}`)).json(); return R === 'tickets' ? after.status === 'closed' : after.available === false; });
  if (!changed) fail(`après le PUT, l'élément devrait être ${R === 'tickets' ? 'clos (status: closed)' : 'prêté (available: false)'} : ${JSON.stringify(after)}`);
  const del = [...(holder(p, name)?.querySelectorAll('button') ?? [])].find((b) => /supprim/i.test(b.textContent));
  if (!del) fail(`la ligne de « ${name} » n'a pas de bouton Supprimer.`);
  del.click();
  if (!(await until(() => p.requests.some((r) => r.method === 'DELETE' && r.path === `/${R}/${created.id}`)))) fail(`le bouton Supprimer n'envoie pas de DELETE /${R}/${created.id}.${p.why()}`);
  if (!(await until(() => !p.text().includes(name)))) fail(`après la suppression, « ${name} » est encore affiché.`);
  if (!(await until(async () => (await api(`/${R}/${created.id}`)).status === 404))) fail("l'API a encore l'élément supprimé.");
}

await (mode === 'list' ? list() : actions());
JS
node "$T/check.mjs" actions "$D/front" "$B" "$R" || exit 1
echo "Contrôle 05 réussi : depuis la page, on crée, modifie et supprime, et les refus de l'API s'affichent."
```

````solution
La solution de référence de cette tâche complète le front : le formulaire, et les boutons de chaque ligne :

```bash
SUBJECT=tickets
cp -R ~/byte-layers/node/courses-node/api-front-challenge/kit/solutions/$SUBJECT/05/. ~/byte-layers/node/api-challenge/
```
````

# Tâche 6 : tester l'API

## Trois tests, sans toucher aux données

<!-- goal: test -->

Écrivez au moins trois tests de l'API, lancés par `npm test` : une création réussie, un corps refusé, un identifiant inconnu. Les tests ne doivent pas modifier les données de `api/data` : donnez-leur un fichier temporaire par `DATA_FILE`.

**Critères :**

15. Le `package.json` de l'API a un script `test`, et `npm test` réussit avec au moins trois tests qui passent, avec node:test, Vitest ou Jest.
16. Après `npm test`, les fichiers de `api/data` n'ont pas changé.
17. Vos tests **échouent** sur une API mutante, qui répond `201` au lieu de `400` et `200` au lieu de `404` : un test qui passe quoi que réponde l'API ne prouve rien.

```hint
Un test démarre l'application lui-même, sur un port libre (`listen(0)`), après avoir réglé `DATA_FILE` vers un dossier temporaire, puis l'appelle avec `fetch` et compare le **statut** reçu à l'attendu. L'étape 07 du lab [Une API CRUD avec Express, brique par brique](https://byte-layers.com/fr/labs/express-api-lab) en écrit trois.
```

```verify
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
```

````solution
La solution de référence de cette tâche ajoute `api/test/api.test.js` et le script `test` :

```bash
SUBJECT=tickets
cp -R ~/byte-layers/node/courses-node/api-front-challenge/kit/solutions/$SUBJECT/06/. ~/byte-layers/node/api-challenge/ && cd ~/byte-layers/node/api-challenge/api && npm test
```
````

# Pour finir

Votre application est complète : une API qui tient son contrat, et un front qui la sert. Pour aller plus loin, sans contrôle : refaites l'API avec NestJS, comme dans le lab [La même API avec NestJS](https://byte-layers.com/fr/labs/nestjs-api-lab), et branchez-y le même front sans changer une ligne, sauf la lecture des erreurs ; ou ajoutez au front un filtre (les tickets ouverts, le matériel disponible).

Pour tout supprimer, arrêtez l'API et le serveur du front avec Ctrl+C, puis :

```exec
rm -rf ~/byte-layers/node/api-challenge
```
