---
title: "05 - Une page par emprunt, une page 404, un journal"
description: "Moins guidé : une route à paramètre /emprunts/:id et sa vue, déclarée au bon endroit ; une page 404 pour un emprunt inconnu et pour toute adresse non prévue ; un middleware qui écrit une ligne de journal par requête. Puis le bilan face au même site écrit avec node:http, le récap et le nettoyage."
---

Dernière étape : chaque livre de la liste devient un lien vers sa propre page, `/emprunts/2` pour Fondation par exemple. Une adresse qui ne correspond à rien doit afficher une vraie page « introuvable » aux couleurs du site, plutôt que le `Cannot GET` d'Express. Et le terminal du site écrira une ligne par requête, avec son statut et sa durée.

Cette étape est **moins guidée** : routes, vues et middlewares, vous les avez tous écrits. Vous avez la consigne, un indice et la solution en recours.

## 05.1 - La page d'un emprunt, et la page 404

<!-- goal: implement -->

🚧 **À écrire** :

- deux vues dans `views` : **`emprunt.ejs`**, qui affiche le livre en titre, puis « Emprunté par … , retour prévu le … . » et un lien de retour à la liste ; **`introuvable.ejs`**, titre « Page introuvable » et le même lien. Reprenez l'en-tête de `emprunts.ejs` (le `<link>` vers la feuille de style) ;
- dans `app.js`, une route **`GET /emprunts/:id`** qui affiche la vue `emprunt` de l'emprunt demandé (`trouver`, à importer), ou répond **404** avec la vue `introuvable` s'il n'existe pas. L'identifiant arrive dans **`req.params`**, en chaîne ;
- en **dernier** dans `app.js`, juste avant `app.listen`, un middleware sans chemin, `app.use((req, res) => { … })`, qui répond 404 avec la vue `introuvable` : il ne reçoit que les requêtes qu'aucune route n'a prises ;
- dans `views/emprunts.ejs`, le livre de chaque ligne devient un lien vers `/emprunts/<%= e.id %>`.

Attention à l'**ordre** : Express essaie les routes dans l'ordre où elles sont déclarées, et `/emprunts/nouveau` correspond aussi à `/emprunts/:id`, avec `id` qui vaudrait `nouveau`. La route à paramètre se déclare donc **après** `/emprunts/nouveau`.

📖 [Les paramètres de route](https://expressjs.com/en/guide/routing.html#route-parameters) · [req.params](https://expressjs.com/en/5x/api/request/#reqparams) · [Répondre 404 (FAQ Express)](https://expressjs.com/en/starter/faq.html#how-do-i-handle-404-responses).

```hint
Trois cas pour `/emprunts/:id` : un emprunt qui existe, un identifiant qu'aucun emprunt n'a, et un identifiant qui n'est pas un nombre (`/emprunts/abc`). Que vaut `Number("abc")`, et que rend `trouver` pour cette valeur ? Si la réponse vous convient, les deux derniers cas n'en font qu'un.
```

```verify
cd ~/byte-layers/node/express-web 2>/dev/null || { echo "Le dossier ~/byte-layers/node/express-web n'existe pas : reprenez l'étape 01."; exit 1; }
LOG=$(mktemp)
PORT=3049 node app.js > "$LOG" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null' EXIT
B=http://localhost:3049
for i in $(seq 1 25); do curl -s -o /dev/null "$B/" && break; sleep 0.2; done
curl -s -o /dev/null "$B/" || { echo "app.js ne démarre pas (le contrôle le lance sur le port 3049) :"; tail -5 "$LOG"; exit 1; }
id=$(curl -s "$B/emprunts.json" | node -p 'JSON.parse(require("fs").readFileSync(0, "utf8")).find((e) => e.livre === "Fondation")?.id')
[ "$id" != undefined ] || { echo "Fondation doit figurer dans /emprunts.json."; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' "$B/emprunts/$id")" = 200 ] || { echo "GET /emprunts/$id doit afficher la page de Fondation (200)."; exit 1; }
curl -s "$B/emprunts/$id" | grep -q 'Fondation' && curl -s "$B/emprunts/$id" | grep -q 'Léa' || { echo "La page /emprunts/$id doit montrer le livre (Fondation) et le lecteur (Léa)."; exit 1; }
curl -s "$B/emprunts" | grep -q "href=\"/emprunts/$id\"" || { echo "Dans la liste, chaque livre doit être un lien vers /emprunts/<id>."; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' "$B/emprunts/nouveau")" = 200 ] && curl -s "$B/emprunts/nouveau" | grep -q 'action="/emprunts"' || { echo "/emprunts/nouveau doit toujours afficher le formulaire : déclarez-la avant /emprunts/:id."; exit 1; }
for u in /emprunts/9999 /emprunts/abc /nulle-part; do
  [ "$(curl -s -o /dev/null -w '%{http_code}' "$B$u")" = 404 ] || { echo "GET $u doit répondre 404."; exit 1; }
  curl -s "$B$u" | grep -q 'Page introuvable' || { echo "GET $u doit afficher la vue introuvable.ejs (« Page introuvable »), pas la page d'Express."; exit 1; }
done
echo "Une page par emprunt, et une page 404 du site pour tout le reste."
```

````solution
`app.js`, les parties qui changent :

```javascript
import { lister, ajouter, trouver } from "./stockage.js";
// …
app.get("/emprunts/nouveau", (req, res) => {
  res.render("nouveau", { erreur: null, valeurs: {} });
});

app.get("/emprunts/:id", async (req, res) => {
  const emprunt = await trouver(Number(req.params.id));
  if (!emprunt) {
    res.status(404).render("introuvable");
    return;
  }
  res.render("emprunt", { emprunt });
});
// …
app.use((req, res) => {
  res.status(404).render("introuvable");
});

app.listen(PORT, () => {
```

`views/emprunt.ejs` :

```html
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title><%= emprunt.livre %></title>
  <link rel="stylesheet" href="/style.css">
</head>
<body>
  <h1><%= emprunt.livre %></h1>
  <p>Emprunté par <%= emprunt.lecteur %>, retour prévu le <%= emprunt.retour %>.</p>
  <p><a href="/emprunts">Retour à la liste</a></p>
</body>
</html>
```

`views/introuvable.ejs` :

```html
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Introuvable</title>
  <link rel="stylesheet" href="/style.css">
</head>
<body>
  <h1>Page introuvable</h1>
  <p><a href="/emprunts">Retour à la liste</a></p>
</body>
</html>
```

`views/emprunts.ejs`, la ligne du tableau :

```html
      <tr><td><a href="/emprunts/<%= e.id %>"><%= e.livre %></a></td><td><%= e.lecteur %></td><td><%= e.retour %></td></tr>
```

Les fichiers complets, écrits par une commande :

```bash
cat > ~/byte-layers/node/express-web/app.js <<'EOF'
import express from "express";
import { join } from "node:path";
import { lister, ajouter, trouver } from "./stockage.js";

const PORT = Number(process.env.PORT ?? 3044);
const app = express();

app.set("view engine", "ejs");
app.set("views", join(import.meta.dirname, "views"));

app.use(express.static(join(import.meta.dirname, "public")));
app.use(express.urlencoded());

app.get("/", (req, res) => {
  res.send("<h1>Emprunts de la bibliothèque</h1>");
});

app.get("/emprunts", async (req, res) => {
  const emprunts = await lister();
  res.render("emprunts", { emprunts });
});

app.get("/emprunts/nouveau", (req, res) => {
  res.render("nouveau", { erreur: null, valeurs: {} });
});

app.get("/emprunts/:id", async (req, res) => {
  const emprunt = await trouver(Number(req.params.id));
  if (!emprunt) {
    res.status(404).render("introuvable");
    return;
  }
  res.render("emprunt", { emprunt });
});

app.post("/emprunts", async (req, res) => {
  const { livre, lecteur, retour } = req.body;
  if (!livre || !lecteur || !retour) {
    res.status(400).render("nouveau", { erreur: "Les trois champs sont obligatoires.", valeurs: req.body });
    return;
  }
  await ajouter({ livre, lecteur, retour });
  res.redirect("/emprunts");
});

app.get("/emprunts.json", async (req, res) => {
  res.json(await lister());
});

app.use((req, res) => {
  res.status(404).render("introuvable");
});

app.listen(PORT, () => {
  console.log(`Site prêt : http://localhost:${PORT}`);
});
EOF
cat > ~/byte-layers/node/express-web/views/emprunt.ejs <<'EOF'
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title><%= emprunt.livre %></title>
  <link rel="stylesheet" href="/style.css">
</head>
<body>
  <h1><%= emprunt.livre %></h1>
  <p>Emprunté par <%= emprunt.lecteur %>, retour prévu le <%= emprunt.retour %>.</p>
  <p><a href="/emprunts">Retour à la liste</a></p>
</body>
</html>
EOF
cat > ~/byte-layers/node/express-web/views/introuvable.ejs <<'EOF'
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Introuvable</title>
  <link rel="stylesheet" href="/style.css">
</head>
<body>
  <h1>Page introuvable</h1>
  <p><a href="/emprunts">Retour à la liste</a></p>
</body>
</html>
EOF
cat > ~/byte-layers/node/express-web/views/emprunts.ejs <<'EOF'
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Emprunts</title>
  <link rel="stylesheet" href="/style.css">
</head>
<body>
  <h1>Emprunts en cours</h1>
  <table>
    <tr><th>Livre</th><th>Lecteur</th><th>Retour prévu</th></tr>
    <% for (const e of emprunts) { %>
      <tr><td><a href="/emprunts/<%= e.id %>"><%= e.livre %></a></td><td><%= e.lecteur %></td><td><%= e.retour %></td></tr>
    <% } %>
  </table>
  <p><%= emprunts.length %> emprunt(s)</p>
  <p><a class="bouton" href="/emprunts/nouveau">Nouvel emprunt</a></p>
</body>
</html>
EOF
```
````

> 🧪 **Expérience : l'ordre des routes.** Dans `app.js`, déplacez la route `/emprunts/:id` **avant** `/emprunts/nouveau`, enregistrez, puis ouvrez `http://localhost:3044/emprunts/nouveau` : la page « Page introuvable » s'affiche, avec le statut 404 dans l'onglet Réseau. Express a pris la première route qui correspondait, `/emprunts/:id`, avec `id` qui vaut `"nouveau"` ; `Number("nouveau")` vaut `NaN`, et aucun emprunt n'a cet identifiant. Remettez `/emprunts/nouveau` en premier.

## 05.2 - Un journal des requêtes

<!-- goal: implement, observe -->

🚧 **À écrire** : dans `app.js`, un middleware de **journal** qui écrit dans le terminal une ligne par requête, de la forme `GET /emprunts 200 3 ms` : la méthode, l'adresse demandée, le statut de la réponse et le temps mis à répondre. Le statut n'est connu qu'une fois la réponse envoyée : cherchez dans la documentation l'événement que la réponse émet à ce moment-là.

Le journal doit aussi voir les requêtes de la feuille de style : choisissez sa place parmi les `app.use` en conséquence.

📖 [Écrire un middleware](https://expressjs.com/en/guide/writing-middleware.html) · [L'événement finish](https://nodejs.org/docs/latest-v24.x/api/http.html#event-finish_1) · [req.originalUrl](https://expressjs.com/en/5x/api/request/#reqoriginalurl).

```hint
Un middleware qui ne répond pas doit passer la main tout de suite, sinon la requête reste sans réponse. La durée, c'est l'heure notée à l'arrivée de la requête, soustraite de l'heure du départ de la réponse. Et `express.static` répond sans passer la main : un middleware placé après lui ne voit jamais `/style.css`.
```

Ouvrez `http://localhost:3044/emprunts` dans le navigateur, cliquez un livre, puis tapez une adresse qui n'existe pas. Regardez le terminal du site à chaque clic.

```gallery
- src: assets/express-detail.png
  caption: "/emprunts/2 : la page de Fondation"
- src: assets/express-404.png
  caption: "Une adresse inconnue : la page 404 du site, avec son lien de retour"
```

Le contrôle lance sa copie du site, lui envoie trois requêtes, puis lit le journal que cette copie a écrit : il y cherche `GET /emprunts 200`, `GET /style.css 200` et `GET /nulle-part 404`, chacune suivie de sa durée. Votre terminal, lui, montre les mêmes lignes pour vos clics.

```verify
cd ~/byte-layers/node/express-web 2>/dev/null || { echo "Le dossier ~/byte-layers/node/express-web n'existe pas : reprenez l'étape 01."; exit 1; }
LOG=$(mktemp)
PORT=3049 node app.js > "$LOG" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null' EXIT
B=http://localhost:3049
for i in $(seq 1 25); do curl -s -o /dev/null "$B/" && break; sleep 0.2; done
curl -s -o /dev/null "$B/" || { echo "app.js ne démarre pas (le contrôle le lance sur le port 3049) :"; tail -5 "$LOG"; exit 1; }
for u in /emprunts /style.css /nulle-part; do curl -s -o /dev/null "$B$u"; done
[ "$(curl -s -o /dev/null -w '%{http_code}' --max-time 3 "$B/emprunts")" = 200 ] || { echo "/emprunts ne répond plus : un middleware qui n'appelle pas next() bloque toutes les requêtes."; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' "$B/style.css")" = 200 ] || { echo "/style.css doit toujours être servi : le journal doit appeler next()."; exit 1; }
sleep 0.3
for l in 'GET /emprunts 200' 'GET /style.css 200' 'GET /nulle-part 404'; do
  grep -Eq "^$l [0-9]+ ms$" "$LOG" || { echo "Le journal n'a pas de ligne « $l … ms ». Ce que le site a écrit :"; tail -5 "$LOG"; exit 1; }
done
echo "Le journal écrit une ligne par requête, avec son statut et sa durée : $(grep -m1 'GET /nulle-part' "$LOG")."
```

````solution
`app.js`, le journal, avant `express.static` :

```javascript
// Journal : une ligne par requête, avec son statut et sa durée
app.use((req, res, next) => {
  const debut = Date.now();
  res.on("finish", () => {
    console.log(req.method, req.originalUrl, res.statusCode, `${Date.now() - debut} ms`);
  });
  next();
});
app.use(express.static(join(import.meta.dirname, "public")));
```

Le fichier complet, écrit par une commande :

```bash
cat > ~/byte-layers/node/express-web/app.js <<'EOF'
import express from "express";
import { join } from "node:path";
import { lister, ajouter, trouver } from "./stockage.js";

const PORT = Number(process.env.PORT ?? 3044);
const app = express();

app.set("view engine", "ejs");
app.set("views", join(import.meta.dirname, "views"));

// Journal : une ligne par requête, avec son statut et sa durée
app.use((req, res, next) => {
  const debut = Date.now();
  res.on("finish", () => {
    console.log(req.method, req.originalUrl, res.statusCode, `${Date.now() - debut} ms`);
  });
  next();
});
app.use(express.static(join(import.meta.dirname, "public")));
app.use(express.urlencoded());

app.get("/", (req, res) => {
  res.send("<h1>Emprunts de la bibliothèque</h1>");
});

app.get("/emprunts", async (req, res) => {
  const emprunts = await lister();
  res.render("emprunts", { emprunts });
});

app.get("/emprunts/nouveau", (req, res) => {
  res.render("nouveau", { erreur: null, valeurs: {} });
});

app.get("/emprunts/:id", async (req, res) => {
  const emprunt = await trouver(Number(req.params.id));
  if (!emprunt) {
    res.status(404).render("introuvable");
    return;
  }
  res.render("emprunt", { emprunt });
});

app.post("/emprunts", async (req, res) => {
  const { livre, lecteur, retour } = req.body;
  if (!livre || !lecteur || !retour) {
    res.status(400).render("nouveau", { erreur: "Les trois champs sont obligatoires.", valeurs: req.body });
    return;
  }
  await ajouter({ livre, lecteur, retour });
  res.redirect("/emprunts");
});

app.get("/emprunts.json", async (req, res) => {
  res.json(await lister());
});

app.use((req, res) => {
  res.status(404).render("introuvable");
});

app.listen(PORT, () => {
  console.log(`Site prêt : http://localhost:${PORT}`);
});
EOF
```
````

## 05.3 - Le bilan : le même site avec node:http

Votre `app.js` tient en une soixantaine de lignes, vues à part. Le même site écrit avec le seul module `node:http` (c'est l'objet du lab [Un serveur HTTP à la main](https://byte-layers.com/fr/labs/node-http-lab)) demanderait d'écrire soi-même tout ce qu'Express a fait ici :

| Pour… | vous avez écrit, avec Express | sans framework, il faudrait |
|---|---|---|
| une route | `app.get("/emprunts", …)` | un `if` sur `req.method` et le chemin découpé par `new URL` |
| un paramètre | `/emprunts/:id`, puis `req.params.id` | découper le chemin soi-même et extraire l'identifiant |
| une page | `res.render("emprunt", { emprunt })` | assembler le HTML en texte et échapper chaque valeur à la main |
| du JSON | `res.json(emprunts)` | `writeHead` avec le `Content-Type`, puis `JSON.stringify` |
| un formulaire | `express.urlencoded()`, puis `req.body` | lire le corps par morceaux (`data`, `end`) et le décoder avec `URLSearchParams` |
| une redirection | `res.redirect("/emprunts")` | `writeHead(302, { Location: "/emprunts" })` puis `end()` |
| les fichiers statiques | `express.static(…)` | lire chaque fichier, deviner son type, gérer le 404 et les `..` |
| la 404 | un middleware en dernier | une branche `else` à la fin des `if` |
| le cache | rien : `ETag` et `304` sont automatiques | calculer l'`ETag` et comparer l'en-tête `If-None-Match` |

Express n'a rien caché : chaque ligne de ce tableau existe dans son code, au-dessus de `node:http`. Ce que vous y gagnez, c'est de ne plus l'écrire, ni l'oublier.

## Récap

- Un projet Express : `npm install express ejs`, `"type": "module"`, puis `express()`, des routes et `app.listen` ; **`node --watch`** relance le site à chaque enregistrement.
- Les routes lisent les données par un module à part, **`stockage.js`**, qui cache le rangement : fichier JSON ou base SQLite, les routes n'en savent rien.
- Une même liste a deux représentations : **`res.render`** une vue **EJS** (`<%= %>` échappe) sur `/emprunts`, **`res.json`** sur `/emprunts.json`.
- Un formulaire se lit avec **`express.urlencoded()`** dans **`req.body`** ; on **valide** côté serveur (400 et le formulaire réaffiché), puis on enregistre et on **redirige** (302), pour que F5 ne renvoie rien.
- Les routes sont essayées **dans l'ordre** : `/emprunts/nouveau` avant `/emprunts/:id`, et un middleware 404 en **dernier** ; un middleware répond ou appelle **`next()`**.

## Nettoyage

Arrêtez le site avec Ctrl+C dans son terminal, puis supprimez le dossier du lab, données comprises :

```exec
rm -rf ~/byte-layers/node/express-web
```
