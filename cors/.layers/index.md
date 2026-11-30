---
title: "CORS : une page qui appelle une API d'une autre origine"
description: "Une page servie sur un port appelle une API sur un autre : la console affiche « blocked by CORS policy » alors que curl répond très bien. Ce qu'est une origine, pourquoi le navigateur retient la réponse, comment l'API autorise une origine avec Access-Control-Allow-Origin, et la requête préalable OPTIONS des PUT et DELETE."
tags:
  - bit
  - nodejs
  - api
  - cors
  - web
difficulty: intermediate
duration: 15
requires: "0.13.0"
contract:
  goal: "Comprendre pourquoi le navigateur bloque une page qui appelle une API d'une autre origine, et comment l'API l'autorise."
  level: intermediate
  profile: [learner, professional]
  knows: ["les requêtes et réponses HTTP, leurs méthodes et en-têtes", "fetch dans une page", "la console et l'onglet Réseau des outils de développement du navigateur"]
  subject: ["origine (schéma, hôte, port)", "politique de même origine", "CORS", "en-tête Access-Control-Allow-Origin", "requête préalable OPTIONS (preflight)"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un front servi sur `http://localhost:3053` appelle une API sur `http://localhost:3052` : la page reste vide, et la console affiche en rouge « blocked by CORS policy ». Pourtant `curl` obtient la réponse sans problème. Vous saurez ce qu'est une **origine**, pourquoi c'est le navigateur qui retient la réponse, comment l'API autorise l'origine de votre front, et ce qu'est la requête `OPTIONS` qui apparaît avant chaque `PUT` ou `DELETE`.

**Prérequis** : appeler une ressource avec `fetch` depuis une page, ce qu'enseigne le bit [Données JSON et fetch](https://byte-layers.com/fr/bits/json-fetch), et les verbes et en-têtes d'une API, dans le bit [Une API REST : ressources, verbes et codes de réponse](https://byte-layers.com/fr/bits/rest-api).

# CORS

Dès que le front et l'API sont deux programmes séparés, ils écoutent sur deux adresses différentes : deux ports en développement, deux noms de domaine en production (`app.exemple.fr` et `api.exemple.fr`). C'est là que CORS entre en jeu, et c'est l'erreur que rencontre presque chaque développeur qui branche son premier front sur son API.

## Une origine : schéma, hôte et port

L'**origine** d'une page est le trio **schéma** (`http` ou `https`), **hôte** (`localhost`, `app.exemple.fr`) et **port** (`3053`, ou 443 par défaut en `https`). Deux adresses ont la même origine seulement si les trois sont identiques :

```scene
lesson: assets/cors.scene.json
step: origin
```

| Page chargée depuis | Ressource appelée | Même origine ? |
|---|---|---|
| `http://localhost:3053/index.html` | `http://localhost:3053/app.js` | oui |
| `http://localhost:3053/` | `http://localhost:3052/loans` | non : le port change |
| `http://localhost:3053/` | `http://127.0.0.1:3053/loans` | non : l'hôte s'écrit autrement |
| `https://app.exemple.fr/` | `https://api.exemple.fr/loans` | non : l'hôte change |

## La requête part, la réponse est retenue

Par défaut, le navigateur applique la **politique de même origine** (*same-origin policy*) : un script peut **envoyer** une requête vers une autre origine, mais il ne peut pas **lire** la réponse, sauf si le serveur l'y autorise. C'est ce que montre la scène :

```scene
lesson: assets/cors.scene.json
step: blocked
```

Voici la vraie console de Chrome, dans ce cas : un front sur le port 3053, une API sur le port 3052 qui n'autorise aucune origine.

```gallery
- src: assets/cors-console.png
  caption: "La page affiche « Failed to fetch » ; la console dit pourquoi : blocked by CORS policy, et la ligne GET finit par net::ERR_FAILED 200 (OK)"
```

Lisez la seconde ligne de la console : `200 (OK)`. L'API a bien répondu ; c'est le navigateur qui a gardé la réponse pour lui. Le script, lui, ne reçoit qu'une erreur réseau générique, `TypeError: Failed to fetch`, sans le détail : seule la console dit la vraie cause. Et `curl`, qui n'est pas un navigateur, n'applique pas cette règle : il obtient la réponse. Pourquoi cette protection ? Sans elle, une page piégée ouverte dans votre navigateur pourrait lire, avec vos cookies, les réponses de votre webmail ou de votre banque.

## L'API autorise l'origine du front

**CORS** (*Cross-Origin Resource Sharing*) est le mécanisme qui permet au serveur de lever cette protection, origine par origine. L'API ajoute à ses réponses l'en-tête **`Access-Control-Allow-Origin`**, avec l'origine autorisée ; le navigateur le compare à l'origine de la page, et livre la réponse s'ils correspondent :

```scene
lesson: assets/cors.scene.json
step: allowed
```

Avec Express, le paquet `cors` écrit ces en-têtes pour vous ; NestJS a la même option intégrée :

```javascript
// Express, avec le paquet cors
app.use(cors({ origin: 'http://localhost:3053' }));

// NestJS
app.enableCors({ origin: 'http://localhost:3053' });
```

`origin: '*'` autoriserait toutes les origines : acceptable pour une API publique en lecture, à éviter dès que l'API sert un seul front connu, et refusé par le navigateur si la requête envoie des cookies (`credentials`).

## PUT, DELETE ou JSON : une requête préalable

Un `GET` simple part directement. Mais une requête qui pourrait modifier des données de façon inhabituelle pour un formulaire HTML (un `PUT`, un `DELETE`, ou un `POST` avec `Content-Type: application/json`) est précédée d'une **requête préalable** (*preflight*) : le navigateur envoie d'abord `OPTIONS` à la même adresse, pour demander la permission.

```scene
lesson: assets/cors.scene.json
step: preflight
```

Voici la vraie réponse d'une API Express avec le paquet `cors`, à la question « l'origine `http://localhost:3053` peut-elle faire un `PUT` avec l'en-tête `content-type` ? » :

```text
HTTP/1.1 204 No Content
Access-Control-Allow-Origin: http://localhost:3053
Access-Control-Allow-Methods: GET,HEAD,PUT,PATCH,POST,DELETE
Access-Control-Allow-Headers: content-type
```

Dans l'onglet **Réseau** des outils de développement, une modification apparaît donc sur deux lignes : la requête préalable (type *preflight*, statut 204), puis la vraie requête. Si l'API ne répond pas à `OPTIONS`, ou oublie `PUT` dans ses méthodes autorisées, la console affiche une erreur CORS sur la requête préalable, et la vraie requête ne part jamais.

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "CORS"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Votre front sur http://localhost:3053 affiche « blocked by CORS policy » en appelant http://localhost:3052/loans, mais curl répond 200. Où se fait la correction ?"
    answers:
      - "Dans l'API : ajouter l'en-tête Access-Control-Allow-Origin: http://localhost:3053 à ses réponses"
      - "Dans le front : ajouter l'en-tête Access-Control-Allow-Origin à la requête fetch"
      - "Dans curl, qui ne vérifie pas assez"
    correct: 1
    explanation: "C'est le serveur qui autorise une origine, par un en-tête de réponse. Un en-tête envoyé par le front n'autorise rien."
  - prompt: "Pourquoi curl obtient-il la réponse alors que la page est bloquée ?"
    answers:
      - "Parce que curl utilise un autre port"
      - "Parce que la politique de même origine est appliquée par le navigateur, pas par le serveur"
      - "Parce que l'API reconnaît curl"
    correct: 2
    explanation: "CORS protège l'utilisateur d'un navigateur ; ce n'est pas une protection de l'API contre les autres clients."
  - prompt: "Dans l'onglet Réseau, un clic sur « Supprimer » montre deux lignes vers /loans/3 : OPTIONS 204, puis DELETE 204. Que s'est-il passé ?"
    answers:
      - "Le front a envoyé deux fois la suppression"
      - "Le navigateur a d'abord demandé la permission (requête préalable), puis envoyé le DELETE"
      - "L'API a renvoyé une redirection"
    correct: 2
    explanation: "Un DELETE vers une autre origine est précédé d'une requête préalable OPTIONS."
```

## Récap

- Une **origine**, c'est le **schéma**, l'**hôte** et le **port** : `localhost:3053` et `localhost:3052` sont deux origines.
- La **politique de même origine** laisse partir la requête mais **retient la réponse** ; la page ne voit que `Failed to fetch`, la console dit « blocked by CORS policy ». `curl` n'est pas concerné.
- L'API autorise une origine avec l'en-tête **`Access-Control-Allow-Origin`** : `cors({ origin })` avec Express, `enableCors({ origin })` avec NestJS. `*` ouvre à tous, et ne marche pas avec les cookies.
- Un `PUT`, un `DELETE` ou un `POST` en JSON est précédé d'une **requête préalable** `OPTIONS`, visible dans l'onglet Réseau.
- CORS protège l'utilisateur d'un navigateur ; il ne remplace ni l'authentification ni les contrôles de l'API.

📖 [CORS (MDN)](https://developer.mozilla.org/fr/docs/Web/HTTP/Guides/CORS) · [La politique de même origine (MDN)](https://developer.mozilla.org/fr/docs/Web/Security/Same-origin_policy) · [Le middleware cors d'Express](https://expressjs.com/en/resources/middleware/cors/) · [CORS dans NestJS](https://docs.nestjs.com/security/cors#getting-started)

Pour écrire le front qui appelle l'API, avec ses chargements et ses erreurs : [Appeler une API depuis une page : créer, modifier, supprimer](https://byte-layers.com/fr/bits/frontend-consumes-api).

```ack
J'ai compris
```
