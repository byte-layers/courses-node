---
title: "Réserver un créneau, même à deux en même temps"
description: "Challenge : construire avec Express et node:sqlite une petite application de réservation de créneaux, qui refuse un créneau déjà pris, y compris quand deux réservations du même créneau arrivent au même instant. Une version fichier JSON en perd une ; une contrainte d'unicité et une transaction n'en laissent passer qu'une. Preuve par des requêtes lancées en parallèle."
tags:
  - challenge
  - nodejs
  - express
  - sqlite
difficulty: intermediate
duration: 120
introTitle: "Le défi"
requires: "0.13.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Construire une application de réservation de créneaux qui refuse un créneau pris, même quand deux réservations arrivent en même temps."
  goal_verbs: [implement, run, test]
  level: intermediate
  profile: [learner, professional]
  knows: ["créer un projet Express 5 : routes, vues EJS, express.urlencoded, redirection après POST", "lire et écrire un fichier JSON avec node:fs/promises", "node:sqlite : DatabaseSync, prepare, run, get, all", "les requêtes paramétrées", "curl dans un terminal"]
  subject: ["refuser une ressource déjà prise : 409 Conflict", "valider une requête : 400 Bad Request", "condition de course (race condition) entre deux requêtes", "contrainte d'unicité (UNIQUE)", "transaction : tout ou rien", "tester en lançant des requêtes en parallèle"]
  proof: verify
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un atelier de réparation de vélos ouvre six **créneaux** chaque matin, de 9 h à 11 h 30, une demi-heure chacun. Les clients réservent en ligne : ils cochent un ou plusieurs créneaux libres, donnent leur nom, et c'est fait. Le samedi matin, à l'ouverture des réservations, tout le monde se connecte en même temps.

Vous construisez cette application avec **Express** et **`node:sqlite`**. La partie visible est simple : une page, un formulaire, une liste. Le défi est ailleurs : **un créneau ne se réserve qu'une fois**, même quand deux clients cliquent sur le même au même instant. Une application qui vérifie « le créneau est-il libre ? » puis l'enregistre peut laisser passer les deux : dès qu'il y a une attente (`await` d'un fichier, d'un service) entre la vérification et l'écriture, ou plusieurs processus qui écrivent dans la même base. Une **contrainte d'unicité** posée dans la base, elle, refuse le second enregistrement quel que soit le déploiement.

Chaque tâche donne un objectif et des critères ; un bouton lance le contrôle correspondant, qui démarre votre application, l'interroge, puis l'arrête. Toute écriture qui produit le bon résultat est acceptée. Les **indices** se dévoilent un par un, du plus vague au plus précis, et la **solution** reste en dernier recours : cherchez d'abord sans indice.

## Avant de commencer

- **Ce qu'il faut savoir** : ce challenge **exige** la stack [Node.js et les bases de données](https://byte-layers.com/fr/stacks/node-databases), en particulier [SQLite avec node:sqlite](https://byte-layers.com/fr/bits/node-sqlite) et [Les requêtes paramétrées](https://byte-layers.com/fr/bits/sql-parameters) ; et, pour Express, [Express : routes, middlewares, vues et formulaires](https://byte-layers.com/fr/bits/express-basics) et le lab [Un site d'emprunts avec Express](https://byte-layers.com/fr/labs/express-web-lab).
- **Ce qu'il faut avoir** : **Node.js 24 (LTS)** et npm, `curl`, et les ports 3046 et 3047 libres.
- **Votre dossier de travail** : `~/byte-layers/node/slots`. Les contrôles n'inspectent que ce dossier, et n'y écrivent rien : ils donnent à votre application un fichier de données temporaire.
- **L'ordre compte** : chaque tâche enrichit l'application de la précédente. Faites-les dans l'ordre.

## Le cahier des charges

L'application est un seul programme, **`server.js`**, lancé par `node server.js` dans `~/byte-layers/node/slots`. Les contrôles la démarrent eux-mêmes ; elle doit donc respecter cette interface :

| Élément | Ce qui est attendu |
|---|---|
| port | lu dans la variable d'environnement **`PORT`**, 3046 par défaut |
| données | rangées dans le fichier dont le chemin est dans **`DATA_FILE`** (un défaut de votre choix sinon), qui doit survivre à un redémarrage |
| créneaux | six par jour : `09:00`, `09:30`, `10:00`, `10:30`, `11:00`, `11:30` |
| `GET /` | une page HTML qui montre les six créneaux, libres ou réservés, et un formulaire `method="post"` vers `/reservations` |
| `GET /creneaux.json` | les six créneaux en JSON, dans l'ordre : `[{ "heure": "09:00", "libre": true }, …]` |
| `POST /reservations` | un corps de formulaire avec un ou plusieurs champs **`creneau`** (l'heure) et un champ **`nom`** |
| réservation acceptée | enregistrée, puis redirection vers `/` (`302` ou `303`) |
| créneau déjà pris | **`409 Conflict`**, rien n'est enregistré |
| nom ou créneau manquant, heure inconnue | **`400 Bad Request`**, rien n'est enregistré |

À la fin, les réservations vivent dans une base SQLite ouverte avec `node:sqlite`, une ligne par créneau réservé, avec son heure (`10:00`) et le nom du client. Aucun autre paquet que `express` et `ejs` n'est nécessaire.

Voici l'application attendue, et ce que voit un client qui coche un créneau qu'un autre vient de prendre juste avant lui :

```gallery
- src: assets/slots-page.png
  caption: "La page : six créneaux, ceux déjà pris grisés, un formulaire"
- src: assets/slots-refused.png
  caption: "11:00 a été pris entre l'affichage et l'envoi : 409, le message, et la page à jour"
```

Et voici le problème du samedi matin, mesuré. Le petit programme `deux-a-la-fois.mjs`, que vous lancerez à la tâche 3, envoie plusieurs réservations du même créneau dans le même instant. Contre une version qui range les réservations dans un fichier JSON et vérifie le créneau avant d'écrire, deux réservations simultanées sont presque toujours acceptées **toutes les deux** : chacune a lu « 10:00 est libre » pendant que l'autre attendait la lecture du fichier, et chaque client croit avoir réservé. Le fichier, lui, n'en garde qu'une : la seconde écriture a écrasé la première. Le compte exact varie d'une machine et d'une série à l'autre. Contre l'application finale, une seule est acceptée, à chaque fois. Lancer deux `curl` à la main montre rarement le problème : il faut que les deux requêtes arrivent ensemble.

# Tâche 1 : réserver un créneau

## Ce qu'il faut faire

<!-- goal: implement, run -->

Créez le projet dans le dossier de travail, puis l'application qui affiche les créneaux et enregistre une réservation. Pour cette première tâche, un fichier JSON suffit, et aucune vérification n'est demandée.

**Critères :**

- `GET /` rend une page HTML avec les six heures et un formulaire en `POST` vers `/reservations` ; un créneau libre s'y coche (`<input type="checkbox" name="creneau" value="09:00">`), un créneau pris est affiché comme réservé ;
- `GET /creneaux.json` rend les six créneaux, tous libres au départ ;
- un `POST /reservations` enregistre le ou les créneaux cochés au nom donné, puis redirige vers `/` ;
- l'application écoute sur `PORT` et range ses données dans `DATA_FILE` ; une réservation survit à un redémarrage.

```hint
Un formulaire envoie un champ coché plusieurs fois sous le même nom : `express.urlencoded()` donne alors un tableau dans `req.body.creneau`, ou une chaîne s'il n'y en a qu'un, ou rien. `[req.body.creneau ?? []].flat()` donne toujours un tableau.
```

```hint
Pour une redirection après un POST, `res.redirect(303, "/")` est le statut le plus précis : il dit au navigateur de suivre avec un GET. `res.redirect("/")`, qui répond 302, est aussi accepté.
```

```hint
Testez sans attendre le contrôle : `PORT=3046 node server.js`, puis `curl -i -d creneau=09:00 -d nom=Alice http://localhost:3046/reservations` et `curl http://localhost:3046/creneaux.json`.
```

```verify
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
```

````solution
Une version qui range les réservations dans un fichier JSON, sans aucune vérification : le projet, l'application et la vue.

```bash
mkdir -p ~/byte-layers/node/slots/views && cd ~/byte-layers/node/slots && npm init -y > /dev/null && npm pkg set type=module && npm install express ejs > /dev/null
cat > ~/byte-layers/node/slots/server.js <<'EOF'
// Version 1 : les réservations dans un fichier JSON, sans aucun contrôle
import express from "express";
import { readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";

const PORT = Number(process.env.PORT ?? 3046);
const DATA_FILE = process.env.DATA_FILE ?? join(import.meta.dirname, "reservations.json");
const HEURES = ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30"];

async function lire() {
  try {
    return JSON.parse(await readFile(DATA_FILE, "utf8"));
  } catch {
    return [];
  }
}

async function creneaux() {
  const reservations = await lire();
  return HEURES.map((heure) => ({ heure, libre: !reservations.some((r) => r.heure === heure) }));
}

const app = express();
app.set("view engine", "ejs");
app.set("views", join(import.meta.dirname, "views"));
app.use(express.urlencoded());

app.get("/", async (req, res) => {
  res.render("index", { creneaux: await creneaux(), erreur: null });
});

app.get("/creneaux.json", async (req, res) => {
  res.json(await creneaux());
});

app.post("/reservations", async (req, res) => {
  const heures = [req.body.creneau ?? []].flat();
  const reservations = await lire();
  for (const heure of heures) {
    reservations.push({ heure, nom: req.body.nom });
  }
  await writeFile(DATA_FILE, JSON.stringify(reservations, null, 2));
  res.redirect(303, "/");
});

app.listen(PORT, () => console.log(`Réservations : http://localhost:${PORT}`));
EOF
cat > ~/byte-layers/node/slots/views/index.ejs <<'EOF'
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Créneaux du jour</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 34rem; margin: 2rem auto; padding: 0 1rem; color: #1e293b; }
    ul { list-style: none; padding: 0; display: grid; gap: 0.4rem; }
    li { border: 1px solid #cbd5e1; border-radius: 6px; padding: 0.5rem 0.75rem; }
    li.pris { background: #f1f5f9; color: #64748b; }
    .erreur { color: #b91c1c; font-weight: 600; }
    button { background: #4f46e5; color: white; border: 0; border-radius: 6px; padding: 0.5rem 0.9rem; font: inherit; }
  </style>
</head>
<body>
  <h1>Créneaux du jour</h1>
  <% if (erreur) { %>
    <p class="erreur"><%= erreur %></p>
  <% } %>
  <form method="post" action="/reservations">
    <ul>
      <% for (const c of creneaux) { %>
        <% if (c.libre) { %>
          <li><label><input type="checkbox" name="creneau" value="<%= c.heure %>"> <%= c.heure %> : libre</label></li>
        <% } else { %>
          <li class="pris"><%= c.heure %> : réservé</li>
        <% } %>
      <% } %>
    </ul>
    <p><label>Votre nom <input name="nom"></label></p>
    <button>Réserver</button>
  </form>
</body>
</html>
EOF
```
````

# Tâche 2 : refuser un créneau pris

## Ce qu'il faut faire

<!-- goal: implement, test -->

Un créneau déjà réservé doit être refusé, et une demande incomplète aussi.

**Critères :**

- réserver un créneau déjà pris répond **409**, avec la page et le message `Le créneau de 09:30 est déjà réservé.` (avec l'heure en cause) ; rien n'est enregistré ;
- une réservation sans nom, sans créneau, ou avec une heure qui n'est pas l'une des six répond **400** ; rien n'est enregistré ;
- une réservation valide marche toujours.

```hint
`res.status(409).render("index", { … })` réaffiche la page avec un message ; la vue reçoit alors une variable `erreur`, qu'elle affiche si elle n'est pas `null`.
```

```hint
Vérifiez tous les créneaux demandés avant d'écrire quoi que ce soit : un refus ne doit laisser aucune trace dans le fichier.
```

```verify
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
```

````solution
La même application, qui valide la demande puis vérifie chaque créneau avant d'écrire. Elle passe ce contrôle, mais pas celui de la tâche 3.

```bash
cat > ~/byte-layers/node/slots/server.js <<'EOF'
// Version 2 : un fichier JSON, et un créneau pris est refusé
import express from "express";
import { readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";

const PORT = Number(process.env.PORT ?? 3046);
const DATA_FILE = process.env.DATA_FILE ?? join(import.meta.dirname, "reservations.json");
const HEURES = ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30"];

async function lire() {
  try {
    return JSON.parse(await readFile(DATA_FILE, "utf8"));
  } catch {
    return [];
  }
}

async function creneaux() {
  const reservations = await lire();
  return HEURES.map((heure) => ({ heure, libre: !reservations.some((r) => r.heure === heure) }));
}

const app = express();
app.set("view engine", "ejs");
app.set("views", join(import.meta.dirname, "views"));
app.use(express.urlencoded());

app.get("/", async (req, res) => {
  res.render("index", { creneaux: await creneaux(), erreur: null });
});

app.get("/creneaux.json", async (req, res) => {
  res.json(await creneaux());
});

app.post("/reservations", async (req, res) => {
  const heures = [req.body.creneau ?? []].flat();
  const nom = (req.body.nom ?? "").trim();
  if (!nom || heures.length === 0 || heures.some((h) => !HEURES.includes(h))) {
    res.status(400).render("index", { creneaux: await creneaux(), erreur: "Choisissez au moins un créneau et donnez votre nom." });
    return;
  }
  const reservations = await lire();
  for (const heure of heures) {
    if (reservations.some((r) => r.heure === heure)) {
      res.status(409).render("index", { creneaux: await creneaux(), erreur: `Le créneau de ${heure} est déjà réservé.` });
      return;
    }
    reservations.push({ heure, nom });
  }
  await writeFile(DATA_FILE, JSON.stringify(reservations, null, 2));
  res.redirect(303, "/");
});

app.listen(PORT, () => console.log(`Réservations : http://localhost:${PORT}`));
EOF
```
````

# Tâche 3 : deux réservations au même instant

## Ce qu'il faut faire

<!-- goal: implement, test -->

Vérifier puis écrire laisse une fenêtre entre les deux dès qu'une attente les sépare, comme le `await` de la lecture du fichier : deux requêtes qui arrivent ensemble lisent toutes deux « libre », puis écrivent toutes deux. Fermez cette fenêtre en confiant la règle à la base.

**Critères :**

- les réservations sont dans une base SQLite, ouverte avec `node:sqlite`, dans le fichier `DATA_FILE` ;
- la base porte une **contrainte d'unicité** sur l'heure du créneau : c'est elle, et non une lecture préalable, qui refuse le second enregistrement ;
- quand dix réservations du même créneau arrivent en même temps, **une seule** est acceptée, et les neuf autres reçoivent **409**.

Avant de changer quoi que ce soit, **mettez votre version de la tâche 2 à l'épreuve**. Le bloc suivant écrit `deux-a-la-fois.mjs` dans votre dossier, démarre votre application sur le port 3047 avec un fichier de données neuf, lui envoie vingt réservations de `10:00` dans le même instant, puis l'arrête :

```exec
cd ~/byte-layers/node/slots
cat > deux-a-la-fois.mjs <<'EOF'
// Envoie plusieurs réservations du même créneau dans le même instant, et compte les réponses
// Usage : node deux-a-la-fois.mjs [port] [créneau] [nombre]   (par défaut : 3046 10:00 2)
const [port = "3046", creneau = "10:00", nombre = "2"] = process.argv.slice(2);

const envoyer = (i) =>
  fetch(`http://localhost:${port}/reservations`, {
    method: "POST",
    redirect: "manual",
    body: new URLSearchParams({ creneau, nom: `Client${i}` }),
  }).then((reponse) => reponse.status);

const statuts = await Promise.all(Array.from({ length: Number(nombre) }, (_, i) => envoyer(i + 1)));
const acceptees = statuts.filter((s) => s === 302 || s === 303).length;
const refusees = statuts.filter((s) => s === 409).length;
console.log(`${statuts.length} réservations de ${creneau} : ${acceptees} acceptée(s), ${refusees} refusée(s) (409)`);
console.log(statuts.join(" "));
EOF
T=$(mktemp -d)
PORT=3047 DATA_FILE="$T/donnees" node server.js > "$T/journal" 2>&1 &
PID=$!
for i in $(seq 1 50); do curl -s -o /dev/null http://localhost:3047/ && break; sleep 0.1; done
node deux-a-la-fois.mjs 3047 10:00 20
kill $PID; wait $PID 2>/dev/null; rm -rf "$T"
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cat > deux-a-la-fois.mjs <<'EOF'` … `EOF` | écrit le programme de test dans votre dossier |
> | `T=$(mktemp -d)` | crée un dossier temporaire, pour que le test n'abîme pas vos propres réservations |
> | `PORT=3047 DATA_FILE="$T/donnees" node server.js … &` | démarre votre application en arrière-plan, sur ce port et ce fichier ; `$!` garde le numéro du processus |
> | `for i in $(seq 1 50); do curl … && break; sleep 0.1; done` | attend, cinq secondes au plus, que l'application réponde |
> | `node deux-a-la-fois.mjs 3047 10:00 20` | le test : le port, le créneau et le nombre de réservations envoyées ensemble, par `fetch` et `Promise.all` |
> | `kill $PID; wait $PID 2>/dev/null; rm -rf "$T"` | arrête l'application, attend qu'elle soit arrêtée sans rien afficher, efface le dossier temporaire |

Contre la version 2, le programme affiche par exemple `20 réservations de 10:00 : 4 acceptée(s), 16 refusée(s) (409)` : quatre clients ont reçu une confirmation pour un seul créneau. Le compte varie d'un lancement à l'autre (de 2 à 7 sur nos essais) ; plus d'une, c'est déjà trop. La version 2 lit le fichier avec `await` : les requêtes qui arrivent pendant cette attente lisent aussi « libre ». C'est pourquoi le contrôle de cette tâche échoue contre elle.

Le contrôle fait la même course, avec dix réservations de `10:00` et dix de `10:30`, puis il ouvre la base, et **c'est là qu'est la vraie preuve** : il cherche la colonne qui range l'heure et exige qu'elle porte, **à elle seule**, une contrainte d'unicité (`UNIQUE` sur cette colonne, ou la clé primaire). La course seule ne suffirait pas : `node:sqlite` est synchrone, et une version qui lit puis écrit sans `await` entre les deux, dans un seul processus, passerait la course sans rien garantir le jour où le site tourne sur deux processus.

```hint
Où la règle « un créneau, une seule réservation » peut-elle vivre pour qu'aucune requête ne puisse la contourner, quel que soit l'ordre d'arrivée ? Cherchez ce que SQLite sait refuser seul, au moment d'écrire.
```

```hint
Une colonne `heure TEXT NOT NULL UNIQUE` suffit : un second `INSERT` de la même heure lève une erreur. Avec `node:sqlite`, cette erreur porte `errcode` 2067 (`SQLITE_CONSTRAINT_UNIQUE`) et le message `UNIQUE constraint failed: reservations.heure`.
```

```hint
Ne lisez plus avant d'écrire : tentez l'`INSERT` dans un `try`, et répondez 409 dans le `catch` quand c'est la contrainte qui a refusé. Toute autre erreur doit remonter (`throw`).
```

```hint
Une base SQLite neuve se prépare au démarrage avec `db.exec("CREATE TABLE IF NOT EXISTS …")`. Les valeurs passent par des `?` et `.run(heure, nom)`, jamais collées dans le texte SQL.
```

```verify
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
```

````solution
La même application sur une base SQLite, avec la contrainte `UNIQUE` sur l'heure. La vue ne change pas.

```bash
cat > ~/byte-layers/node/slots/server.js <<'EOF'
// Version 3 : une base SQLite, et une contrainte d'unicité sur le créneau
import express from "express";
import { DatabaseSync } from "node:sqlite";
import { join } from "node:path";

const PORT = Number(process.env.PORT ?? 3046);
const DATA_FILE = process.env.DATA_FILE ?? join(import.meta.dirname, "reservations.db");
const HEURES = ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30"];

const db = new DatabaseSync(DATA_FILE);
db.exec(`CREATE TABLE IF NOT EXISTS reservations (
  id INTEGER PRIMARY KEY,
  heure TEXT NOT NULL UNIQUE,
  nom TEXT NOT NULL
)`);

function creneaux() {
  const prises = db.prepare("SELECT heure FROM reservations").all().map((r) => r.heure);
  return HEURES.map((heure) => ({ heure, libre: !prises.includes(heure) }));
}

const app = express();
app.set("view engine", "ejs");
app.set("views", join(import.meta.dirname, "views"));
app.use(express.urlencoded());

app.get("/", (req, res) => {
  res.render("index", { creneaux: creneaux(), erreur: null });
});

app.get("/creneaux.json", (req, res) => {
  res.json(creneaux());
});

app.post("/reservations", (req, res) => {
  const heures = [req.body.creneau ?? []].flat();
  const nom = (req.body.nom ?? "").trim();
  if (!nom || heures.length === 0 || heures.some((h) => !HEURES.includes(h))) {
    res.status(400).render("index", { creneaux: creneaux(), erreur: "Choisissez au moins un créneau et donnez votre nom." });
    return;
  }
  const inserer = db.prepare("INSERT INTO reservations (heure, nom) VALUES (?, ?)");
  for (const heure of heures) {
    try {
      inserer.run(heure, nom);
    } catch (erreur) {
      if (erreur.errcode !== 2067) throw erreur; // 2067 : SQLITE_CONSTRAINT_UNIQUE
      res.status(409).render("index", { creneaux: creneaux(), erreur: `Le créneau de ${heure} est déjà réservé.` });
      return;
    }
  }
  res.redirect(303, "/");
});

app.listen(PORT, () => console.log(`Réservations : http://localhost:${PORT}`));
EOF
```
````

## Relancer la course

<!-- goal: test -->

Relancez le même test contre votre nouvelle version :

```exec
cd ~/byte-layers/node/slots
T=$(mktemp -d)
PORT=3047 DATA_FILE="$T/donnees" node server.js > "$T/journal" 2>&1 &
PID=$!
for i in $(seq 1 50); do curl -s -o /dev/null http://localhost:3047/ && break; sleep 0.1; done
node deux-a-la-fois.mjs 3047 10:00 20
kill $PID; wait $PID 2>/dev/null; rm -rf "$T"
```

Il affiche `20 réservations de 10:00 : 1 acceptée(s), 19 refusée(s) (409)`, à chaque fois : la base a refusé dix-neuf `INSERT`.

# Tâche 4 : plusieurs créneaux, tout ou rien

## Ce qu'il faut faire

<!-- goal: implement, test -->

Un client peut cocher plusieurs créneaux. Si l'un d'eux est déjà pris, il ne veut **aucun** des autres : sa demande est refusée en entier.

**Critères :**

- une demande de `10:30` et `11:00`, quand `11:00` est déjà pris, répond **409**, et `10:30` reste **libre** ;
- une demande de deux créneaux libres les réserve tous les deux ;
- tout ce qui marchait aux tâches précédentes marche encore.

```hint
Les insertions d'une même demande doivent réussir ensemble ou échouer ensemble. Cherchez le mot SQL qui regroupe plusieurs écritures en une seule.
```

```hint
Une **transaction** regroupe plusieurs écritures : elles sont toutes gardées (`COMMIT`) ou toutes annulées (`ROLLBACK`). Avec `node:sqlite`, elle s'ouvre et se ferme par `db.exec("BEGIN")`, `db.exec("COMMIT")`, `db.exec("ROLLBACK")`.
```

```hint
`BEGIN IMMEDIATE` prend le verrou d'écriture dès l'ouverture de la transaction : aucune autre connexion ne peut écrire avant le `COMMIT` ou le `ROLLBACK`. N'oubliez pas le `ROLLBACK` avant de répondre 409, sinon la transaction reste ouverte.
```

```verify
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
```

````solution
La même application, avec une transaction autour des insertions d'une demande.

```bash
cat > ~/byte-layers/node/slots/server.js <<'EOF'
// Version 4 : une base SQLite, une contrainte d'unicité et une transaction
import express from "express";
import { DatabaseSync } from "node:sqlite";
import { join } from "node:path";

const PORT = Number(process.env.PORT ?? 3046);
const DATA_FILE = process.env.DATA_FILE ?? join(import.meta.dirname, "reservations.db");
const HEURES = ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30"];

const db = new DatabaseSync(DATA_FILE);
db.exec(`CREATE TABLE IF NOT EXISTS reservations (
  id INTEGER PRIMARY KEY,
  heure TEXT NOT NULL UNIQUE,
  nom TEXT NOT NULL
)`);

function creneaux() {
  const prises = db.prepare("SELECT heure FROM reservations").all().map((r) => r.heure);
  return HEURES.map((heure) => ({ heure, libre: !prises.includes(heure) }));
}

const app = express();
app.set("view engine", "ejs");
app.set("views", join(import.meta.dirname, "views"));
app.use(express.urlencoded());

app.get("/", (req, res) => {
  res.render("index", { creneaux: creneaux(), erreur: null });
});

app.get("/creneaux.json", (req, res) => {
  res.json(creneaux());
});

app.post("/reservations", (req, res) => {
  const heures = [req.body.creneau ?? []].flat();
  const nom = (req.body.nom ?? "").trim();
  if (!nom || heures.length === 0 || heures.some((h) => !HEURES.includes(h))) {
    res.status(400).render("index", { creneaux: creneaux(), erreur: "Choisissez au moins un créneau et donnez votre nom." });
    return;
  }
  const inserer = db.prepare("INSERT INTO reservations (heure, nom) VALUES (?, ?)");
  db.exec("BEGIN IMMEDIATE");
  for (const heure of heures) {
    try {
      inserer.run(heure, nom);
    } catch (erreur) {
      db.exec("ROLLBACK");
      if (erreur.errcode !== 2067) throw erreur; // 2067 : SQLITE_CONSTRAINT_UNIQUE
      res.status(409).render("index", { creneaux: creneaux(), erreur: `Le créneau de ${heure} est déjà réservé.` });
      return;
    }
  }
  db.exec("COMMIT");
  res.redirect(303, "/");
});

app.listen(PORT, () => console.log(`Réservations : http://localhost:${PORT}`));
EOF
```
````
