---
title: "Express : routes, middlewares, vues et formulaires"
description: "Les quatre outils d'Express 5 pour un site : des routes avec paramètres (et l'ordre où elles sont déclarées), des middlewares dont express.static, des vues EJS qui échappent le HTML, et des formulaires lus par express.urlencoded puis suivis d'une redirection, pour que F5 ne renvoie pas le POST."
tags:
  - bit
  - nodejs
  - express
  - http
difficulty: intermediate
duration: 20
requires: "0.10.0"
contract:
  goal: "Comprendre les routes, les middlewares, les vues et les formulaires d'Express."
  level: intermediate
  profile: [learner, professional]
  knows: ["écrire et lancer un script Node.js", "un serveur HTTP écrit avec node:http : createServer, req, res", "installer un paquet avec npm", "HTML : une liste, un lien, un formulaire"]
  subject: ["app.get, app.post", "req.params et req.query", "ordre des routes", "middleware et next()", "express.static", "express.json et express.urlencoded", "res.send, res.json, res.render", "vues EJS : <%= %> et <%- %>", "redirection après POST", "double envoi d'une réponse", "Express 5 face à Express 4"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

**Express** est le framework web le plus utilisé de Node.js. Il prend en charge ce qu'un serveur `node:http` écrit à la main : les routes, la lecture du corps, les fichiers statiques, les pages HTML. Ce bit lit une petite application de livres, `app.js`, en **Express 5** (5.3 en novembre 2026), sur le port 3048 : ses routes, ses middlewares, ses vues EJS et son formulaire.

**Prérequis** : [Un serveur HTTP avec l'API de Node](https://byte-layers.com/fr/bits/node-http-server), pour `req` et `res`, et [Les frameworks web de Node](https://byte-layers.com/fr/bits/node-frameworks), pour l'idée de middleware.

# Express : routes, middlewares, vues et formulaires

L'application de livres de ce bit se crée dans un dossier vide, en modules ES, avec deux paquets : `express` et `ejs`, le moteur de vues.

```bash
npm init -y
npm pkg set type=module
npm install express ejs
```

Voici `app.js` en entier ; chaque section en lit une partie.

```javascript
import express from "express";

const app = express();
const livres = [{ id: 1, titre: "Dune" }, { id: 2, titre: "Fondation" }];

app.set("view engine", "ejs");
app.use((req, res, next) => {
  console.log(req.method, req.originalUrl);
  next();
});
app.use(express.static("public"));
app.use(express.urlencoded());

app.get("/livres", (req, res) => {
  const q = (req.query.q ?? "").toLowerCase();
  res.render("livres", { livres: livres.filter((l) => l.titre.toLowerCase().includes(q)) });
});
app.get("/livres/nouveau", (req, res) => res.render("nouveau"));
app.get("/livres/:id", (req, res) => {
  const livre = livres.find((l) => l.id === Number(req.params.id));
  if (!livre) return res.status(404).send("Livre introuvable");
  res.json(livre);
});
app.post("/livres", (req, res) => {
  livres.push({ id: livres.length + 1, titre: req.body.titre });
  res.redirect("/livres");
});

app.listen(3048, () => console.log("http://localhost:3048"));
```

## Les routes : une méthode, un chemin, une fonction

Avec `node:http`, chaque route était un `if` sur la méthode et le chemin. Avec Express, `app.get(chemin, fonction)` et `app.post(chemin, fonction)` déclarent chacune une **route**. Un segment qui commence par `:` est un **paramètre** : pour `/livres/2`, **`req.params.id`** vaut `"2"`, un **texte**, d'où le `Number(…)`. Les paramètres après le `?` arrivent dans **`req.query`** : `/livres?q=dun` donne `req.query.q === "dun"`. Pour répondre, la fonction appelle **`res.send`** (texte ou HTML) ou **`res.json`**, qui pose `Content-Type: application/json`. Un `res.status(404)` placé avant change le statut.

```scene
lesson: assets/express.scene.json
step: routes
```

Express essaie les routes **dans l'ordre où elles sont déclarées**. Placez `/livres/nouveau` après `/livres/:id`, et `curl -i http://localhost:3048/livres/nouveau` répond `404 Not Found` et `Livre introuvable` : `:id` a pris la valeur `nouveau`. Les chemins précis d'abord, les chemins à paramètre ensuite.

Autre piège : envoyer **deux réponses** à une même requête. Un `res.send(…)` suivi d'un `res.json(…)` envoie la première et lève dans le terminal `Error [ERR_HTTP_HEADERS_SENT]: Cannot set headers after they are sent to the client`. D'où le `return` devant le `res.status(404).send(…)` : il arrête la fonction.

## Les middlewares : une chaîne que chaque requête traverse

**`app.use(fonction)`** ajoute un **middleware** : une fonction `(req, res, next)` appelée pour chaque requête, dans l'ordre des `app.use`. Elle **répond**, ou elle appelle **`next()`** pour passer la main ; si elle ne fait ni l'un ni l'autre, la requête reste sans réponse. Le premier middleware de `app.js` écrit un journal ; **`express.static("public")`** sert les fichiers du dossier `public/` (`/style.css` renvoie `public/style.css`, en `text/css`) et passe la main quand aucun fichier ne correspond.

```scene
lesson: assets/express.scene.json
step: middlewares
```

Deux middlewares livrés avec Express 5 lisent le **corps** d'une requête et le rangent dans **`req.body`** : **`express.json()`** pour du JSON, **`express.urlencoded()`** pour un formulaire HTML. Sans eux, `req.body` vaut `undefined`. Le paquet `body-parser`, qu'on installait à part autrefois, est inclus dans Express : rien à ajouter.

## Les vues EJS : une page remplie avec des données

`app.set("view engine", "ejs")` choisit **EJS** pour les vues, des fichiers `.ejs` rangés dans le dossier `views`. **`res.render("livres", { livres })`** remplit la vue `livres.ejs` avec ces données et envoie la page en `text/html`. Dans une vue, `<% … %>` exécute du JavaScript (une boucle) et **`<%= … %>`** affiche une valeur. Le fichier `livres.ejs`, dans `views` :

```html
<link rel="stylesheet" href="/style.css">
<h1>Livres</h1>
<ul>
  <% for (const livre of livres) { %>
    <li><%= livre.titre %></li>
  <% } %>
</ul>
```

Et si un titre saisi contient du HTML, que devient-il dans la page ?

```scene
lesson: assets/express.scene.json
step: views
```

`<%= %>` **échappe** le HTML : un titre saisi `<b>Kindred</b>` arrive dans la page en `<li>&lt;b&gt;Kindred&lt;/b&gt;</li>`, et s'affiche tel quel. `<%- %>` n'échappe rien : un texte saisi par un visiteur y deviendrait du HTML, voire un script, dans la page des autres.

## Les formulaires, puis une redirection après le POST

Un formulaire HTML `<form method="post" action="/livres">` envoie ses champs dans le corps, au format `titre=Kindred`. Avec `express.urlencoded()`, la route les lit dans `req.body.titre`. Le fichier `nouveau.ejs`, dans `views` :

```html
<form method="post" action="/livres">
  <input name="titre">
  <button>Ajouter</button>
</form>
```

Que se passe-t-il quand on appuie sur F5 juste après l'envoi du formulaire ?

```scene
lesson: assets/express.scene.json
step: forms
```

Si la route du `POST` répondait par la page de la liste, la dernière requête de l'onglet resterait ce `POST` : F5 proposerait de **renvoyer le formulaire**, et le livre serait ajouté deux fois. **`res.redirect("/livres")`** répond `302 Found` avec l'en-tête `Location: /livres` ; le navigateur suit avec un `GET`, et F5 ne recharge plus que la liste. On appelle ce schéma **redirection après POST** (*Post/Redirect/Get*).

## Express 5 face à Express 4

Beaucoup de tutoriels sont écrits pour Express 4. Ce qui change pour le code de ce bit :

| Express 4 | Express 5 |
|---|---|
| Node.js 0.10 et plus | Node.js 18 et plus |
| une promesse rejetée dans une fonction `async` échappe à Express : elle arrête tout le processus (*unhandled rejection*), et curl reçoit `Empty reply from server` | une promesse rejetée est passée au gestionnaire d'erreurs, comme `next(err)` : réponse 500, le site continue |
| `app.get("/*", …)` | un joker nommé : `app.get("/*splat", …)` |
| `express.urlencoded()` lit les objets imbriqués par défaut | `extended: false` par défaut |
| `res.redirect("back")`, `res.redirect(url, 301)` | retirés ; `res.redirect(301, url)` |
| `app.del`, `req.param(nom)`, `res.sendfile` | retirés : `app.delete`, `req.params`, `res.sendFile` |

> 📖 [Le routage](https://expressjs.com/en/guide/routing.html#route-parameters) · [Écrire un middleware](https://expressjs.com/en/guide/writing-middleware.html) · [express.static](https://expressjs.com/en/starter/static-files.html) · [Les moteurs de vues](https://expressjs.com/en/guide/using-template-engines.html) · [res.redirect](https://expressjs.com/en/5x/api/response/#resredirect) · [Passer à Express 5](https://expressjs.com/en/guide/migrating-5.html#path-route-matching-syntax) · [EJS, les balises](https://ejs.co/docs/#tags)

## Quatre questions sur Express

```quiz
title: "Express : routes, middlewares, vues et formulaires"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "app.get(\"/livres/:id\", …) est déclarée avant app.get(\"/livres/nouveau\", …). Que reçoit GET /livres/nouveau ?"
    answers:
      - "Le formulaire : Express choisit la route la plus précise"
      - "La route /livres/:id, avec req.params.id qui vaut \"nouveau\""
      - "Une erreur au démarrage"
    correct: 2
    explanation: "Express essaie les routes dans l'ordre de déclaration et prend la première qui correspond. La route précise doit venir avant la route à paramètre."
  - prompt: "Un middleware écrit un journal, mais oublie d'appeler next() et ne répond pas. Que se passe-t-il ?"
    answers:
      - "La requête reste sans réponse : le client attend"
      - "Express appelle la route suivante quand même"
      - "Express répond 404"
    correct: 1
    explanation: "Un middleware répond ou passe la main avec next(). Sans l'un ni l'autre, la chaîne s'arrête là et la réponse n'est jamais envoyée."
  - prompt: "Un visiteur saisit le titre <b>Kindred</b>. La vue l'affiche avec <%= livre.titre %>. Que voit-on ?"
    answers:
      - "Kindred, en gras"
      - "Le texte <b>Kindred</b>, chevrons compris"
      - "Rien : EJS supprime le HTML"
    correct: 2
    explanation: "<%= %> échappe le HTML : les chevrons deviennent &lt; et &gt;, et le navigateur les affiche. <%- %> les laisserait passer."
  - prompt: "Pourquoi répondre à un POST de formulaire par res.redirect plutôt que par res.render ?"
    answers:
      - "res.render ne fonctionne pas après un POST"
      - "Pour que la dernière requête de l'onglet soit un GET : F5 ne renvoie pas le formulaire"
      - "Pour aller plus vite"
    correct: 2
    explanation: "Après la redirection (302 Location /livres), le navigateur fait un GET. Recharger la page ne renvoie plus le POST, donc n'ajoute rien une deuxième fois."
```

## Récap

- **Routes** : `app.get`, `app.post`, des paramètres dans **`req.params`** (des textes) et **`req.query`** ; essayées **dans l'ordre de déclaration**, les chemins précis d'abord ; **une seule réponse** par requête.
- **Middlewares** : `app.use((req, res, next) => …)`, qui répondent ou appellent **`next()`** ; **`express.static`** sert un dossier ; **`express.json()`** et **`express.urlencoded()`** remplissent `req.body`.
- **Vues** : `res.render(vue, données)` avec **EJS** ; **`<%= %>`** échappe le HTML, `<%- %>` non.
- **Formulaires** : répondre au `POST` par **`res.redirect`**, pour que F5 ne renvoie rien.
- **Express 5** : Node.js 18 et plus, erreurs `async` prises en charge, jokers nommés.

Pour le construire vous-même : [Un site d'emprunts avec Express](https://byte-layers.com/fr/labs/express-web-lab).

```ack
J'ai compris
```
