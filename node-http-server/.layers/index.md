---
title: "Un serveur HTTP avec l'API de Node"
description: "Ce que fait un serveur HTTP écrit avec le seul module node:http : une fonction appelée à chaque requête, une requête lue (méthode, adresse, en-têtes), une réponse construite (statut, Content-Type, corps, res.end), des routes écrites à la main, et un corps de requête qui arrive par morceaux."
tags:
  - bit
  - nodejs
  - http
  - server
difficulty: intermediate
duration: 20
requires: "0.10.0"
contract:
  goal: "Comprendre comment un serveur HTTP écrit avec l'API de Node reçoit une requête et construit sa réponse."
  level: intermediate
  profile: [learner, professional]
  knows: ["écrire et lancer un script Node.js", "import des modules ES", "les événements et les fonctions de rappel (callbacks)", "ce qu'est une requête HTTP : méthode, adresse, en-têtes", "lancer curl dans un terminal"]
  subject: ["createServer et la fonction de rappel", "req : method, url, headers", "new URL et searchParams", "res : writeHead, setHeader, end", "Content-Type", "routes écrites à la main", "statut 404", "corps de requête par morceaux (data, end)"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un serveur HTTP en Node.js tient en un appel : **`createServer`**, du module `node:http`, livré avec Node. Tout le reste, c'est vous qui l'écrivez : lire la requête, choisir quoi répondre, écrire les en-têtes, envoyer le corps, et lire ce que le client envoie. Ce bit montre chacun de ces gestes sur un petit serveur de bibliothèque, `server.js`, sur le port 3045.

**Prérequis** : [Node.js et le réseau : TCP, UDP et HTTP](https://byte-layers.com/fr/bits/node-network), pour HTTP au-dessus de TCP, et [La boucle d'événements et l'asynchrone](https://byte-layers.com/fr/bits/node-async), pour les fonctions appelées quand un événement arrive.

# Un serveur HTTP avec l'API de Node

Le serveur complet de ce bit, `server.js`, tient en vingt lignes. Les sections qui suivent le lisent morceau par morceau.

```javascript
import { createServer } from "node:http";

const livres = [{ titre: "Dune", auteur: "Frank Herbert" }, { titre: "Fondation", auteur: "Isaac Asimov" }];

const server = createServer((req, res) => {
  const url = new URL(req.url, `http://${req.headers.host}`);
  console.log(req.method, url.pathname, url.searchParams.get("auteur"));

  if (req.method === "GET" && url.pathname === "/") {
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
    res.end("<h1>Bibliothèque</h1>");
  } else if (req.method === "GET" && url.pathname === "/livres") {
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(JSON.stringify(livres));
  } else {
    res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
    res.end("Page introuvable\n");
  }
});

server.listen(3045, () => console.log("http://localhost:3045"));
```

## createServer : une fonction appelée à chaque requête

`createServer` reçoit une **fonction de rappel**, `(req, res) => { … }`. Node ne l'appelle pas au démarrage : il l'appelle **une fois par requête**, avec deux objets, `req` (la requête qui arrive) et `res` (la réponse à construire). `server.listen(3045)` ouvre le port ; le programme ne s'arrête plus, il attend.

```scene
lesson: assets/server.scene.json
step: handler
```

Un navigateur qui ouvre `http://localhost:3045` envoie souvent **deux** requêtes : la page, puis `/favicon.ico`, l'icône de l'onglet. Le terminal du serveur affiche alors deux lignes : la fonction a été appelée deux fois.

## La requête : méthode, adresse, en-têtes

`req.method` donne la **méthode** (`GET`, `POST`…) et `req.headers` les **en-têtes**, avec des noms en minuscules (`req.headers.accept`, `req.headers["content-type"]`). `req.url`, lui, n'est qu'un texte : le chemin et les paramètres collés, `/livres?auteur=asimov`. **`new URL(req.url, base)`** le découpe ; la base, ici `http://` suivi de l'en-tête `Host`, n'est là que parce que `URL` exige une adresse complète.

```scene
lesson: assets/server.scene.json
step: request
```

Pour `curl "http://localhost:3045/livres?auteur=asimov"`, le serveur écrit `GET /livres asimov` : `url.pathname` vaut `/livres` et `url.searchParams.get("auteur")` vaut `asimov`. Un paramètre absent donne `null`.

## La réponse : statut, Content-Type, corps, et res.end

**`res.writeHead(statut, en-têtes)`** fixe le code de statut et les en-têtes en une fois ; `res.setHeader(nom, valeur)` les pose un par un (le statut est alors 200 par défaut). L'en-tête **`Content-Type`** dit au client comment lire le corps : `text/html` pour une page, `application/json` pour des données, et `charset=utf-8` pour que les accents arrivent intacts. Enfin **`res.end(corps)`** envoie le corps et **termine** la réponse.

```scene
lesson: assets/server.scene.json
step: response
```

Oublier `res.end` ne provoque aucune erreur côté serveur : le client reçoit le début et attend la fin. Avec `curl --max-time 3`, cela donne `curl: (28) Operation timed out after 3004 milliseconds with 7 bytes received`. Le navigateur, lui, tourne indéfiniment.

`curl -i` montre la réponse entière, en-têtes compris :

```text
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Date: Mon, 30 Nov 2026 00:27:53 GMT
Connection: keep-alive
Keep-Alive: timeout=5
Transfer-Encoding: chunked

<h1>Bibliothèque</h1>
```

## Des routes écrites à la main

Une **route**, c'est une méthode et un chemin associés à une réponse. L'API de Node n'en connaît pas : vous les écrivez avec des `if`, qui testent **la méthode et le chemin** ensemble. La dernière branche, celle où rien n'a correspondu, répond **404**. L'oublier, c'est laisser la requête sans réponse, comme un `res.end` oublié.

```scene
lesson: assets/server.scene.json
step: routes
```

Dans `server.js`, `GET /livre` (faute de frappe) et `POST /livres` (méthode non prévue) répondent tous deux `404 Not Found`. Un vrai serveur répondrait plutôt `405 Method Not Allowed` au second : à vous, encore, de l'écrire.

## Le corps d'une requête arrive par morceaux

Un `POST` envoie un **corps** : un formulaire, du JSON. Node appelle votre fonction dès que les en-têtes sont arrivés, **avant** le corps. `req` émet alors un événement **`data`** pour chaque morceau (*chunk*), puis **`end`** quand tout est là :

```javascript
import { createServer } from "node:http";

createServer((req, res) => {
  let corps = "";
  req.on("data", (morceau) => {
    console.log("morceau reçu :", morceau.length, "octets");
    corps += morceau;
  });
  req.on("end", () => {
    console.log("corps complet :", corps.length, "caractères");
    res.end("reçu\n");
  });
}).listen(3045);
```

Et quand le corps est grand, comment arrive-t-il ?

```scene
lesson: assets/server.scene.json
step: body
```

Un petit JSON comme `{"titre":"Kindred"}` arrive en un seul morceau de 19 octets, ce qui cache le découpage. Avec 200 000 caractères envoyés par `curl --data-binary`, ce serveur a reçu quatre morceaux, de 65 385, 65 536, 65 536 et 3 543 octets. Le `JSON.parse(corps)` se fait donc dans `end`, jamais avant, et dans un `try` : un client peut envoyer n'importe quoi. Le même code s'écrit aussi `for await (const morceau of req) corps += morceau;`.

> 📖 [http.createServer](https://nodejs.org/docs/latest-v24.x/api/http.html#httpcreateserveroptions-requestlistener) · [La requête, http.IncomingMessage](https://nodejs.org/docs/latest-v24.x/api/http.html#class-httpincomingmessage) · [La réponse, http.ServerResponse](https://nodejs.org/docs/latest-v24.x/api/http.html#class-httpserverresponse) · [response.end](https://nodejs.org/docs/latest-v24.x/api/http.html#responseenddata-encoding-callback) · [Anatomie d'une transaction HTTP](https://nodejs.org/learn/http/anatomy-of-an-http-transaction) · [L'objet URL](https://nodejs.org/docs/latest-v24.x/api/url.html#class-url)

## Quatre questions sur le serveur HTTP

```quiz
title: "Un serveur HTTP avec l'API de Node"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Quand Node appelle-t-il la fonction donnée à createServer ?"
    answers:
      - "Une fois, quand server.listen ouvre le port"
      - "À chaque requête reçue, avec req et res"
      - "Seulement pour les requêtes GET"
    correct: 2
    explanation: "La fonction est rappelée pour chaque requête, quelle que soit sa méthode : c'est à elle de regarder req.method et le chemin."
  - prompt: "La fonction écrit res.writeHead(200, …) puis res.write(\"Bonjour\"), et rien d'autre. Que voit curl ?"
    answers:
      - "Bonjour, puis curl rend la main normalement"
      - "Une erreur 500"
      - "Bonjour, puis curl attend jusqu'à son délai : la réponse n'est jamais terminée"
    correct: 3
    explanation: "Sans res.end, la réponse reste ouverte. Le serveur ne signale rien ; le client attend la fin, jusqu'à Operation timed out."
  - prompt: "Pour la requête GET /livres?auteur=asimov, que vaut req.url ?"
    answers:
      - "/livres"
      - "/livres?auteur=asimov"
      - "http://localhost:3045/livres"
    correct: 2
    explanation: "req.url est le chemin et les paramètres, tels quels. new URL(req.url, base) les sépare en pathname et searchParams."
  - prompt: "Pourquoi le JSON.parse du corps se fait-il dans l'événement end ?"
    answers:
      - "Parce que le corps arrive par morceaux : avant end, il peut être incomplet"
      - "Parce que JSON.parse est asynchrone"
      - "Parce que data n'est émis que pour les formulaires"
    correct: 1
    explanation: "Un grand corps arrive en plusieurs événements data. Seul end garantit que tout est arrivé."
```

## Récap

- **`createServer((req, res) => { … })`** : une fonction appelée **à chaque requête** ; `listen(port)` ouvre le port.
- **`req`** : `method`, `url` (un texte, découpé par **`new URL`** en `pathname` et `searchParams`), `headers` en minuscules.
- **`res`** : `writeHead` ou `setHeader` pour le statut et les en-têtes, dont **`Content-Type`** ; **`res.end`** termine la réponse, et sans lui le client attend.
- Les **routes** sont des `if` sur la méthode et le chemin, avec une dernière branche **404**.
- Le **corps** d'une requête arrive par morceaux : `data` pour chacun, `end` à la fin, et c'est seulement là qu'on le lit.

Pour l'écrire vous-même : [Un serveur HTTP à la main](https://byte-layers.com/fr/labs/node-http-lab). Et pour ce qu'un framework écrit à votre place : [Les frameworks web de Node](https://byte-layers.com/fr/bits/node-frameworks).

```ack
J'ai compris
```
