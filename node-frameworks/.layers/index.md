---
title: "Les frameworks web de Node"
description: "Ce qu'un framework web écrit à votre place au-dessus de node:http, et d'où viennent les principaux : Express (2009), rebâti sur Connect en 2010, et ses middlewares, les micro-frameworks Koa et Fastify, les frameworks complets LoopBack et AdonisJS, et Nest, qui structure un projet posé sur Express ou Fastify."
tags:
  - bit
  - nodejs
  - http
  - frameworks
difficulty: intermediate
duration: 15
requires: "0.10.0"
contract:
  goal: "Connaître l'histoire et les familles des frameworks web Node, et ce que chacun prend en charge."
  level: intermediate
  profile: [learner, professional]
  knows: ["écrire et lancer un script Node.js", "un serveur HTTP écrit avec node:http : createServer, req, res", "ce qu'est une route : une méthode et un chemin", "installer un paquet avec npm"]
  subject: ["ce que node:http laisse à écrire", "middleware", "Connect et Express", "micro-framework", "Koa", "Fastify et la validation par schéma", "framework complet", "LoopBack", "AdonisJS", "Nest au-dessus d'Express ou de Fastify"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Avec le seul module `node:http`, un serveur web se construit à la main : chaque route, la lecture du corps, les fichiers statiques, les pages HTML. Un **framework web** écrit une partie de ce code à votre place, toujours au-dessus de `node:http`. Il en existe des dizaines ; ce bit retient les plus utilisés, dans l'ordre où ils sont apparus, et ce que chacun prend en charge.

**Prérequis** : [Un serveur HTTP avec l'API de Node](https://byte-layers.com/fr/bits/node-http-server), pour ce que `createServer`, `req` et `res` font et ne font pas.

# Deux familles de frameworks, et Nest entre les deux

Les frameworks web de Node se rangent en deux familles. Les **micro-frameworks** donnent des routes et une chaîne de **middlewares**, et vous laissent choisir le reste. Les **frameworks complets** livrent tout un projet organisé : base de données, validation, authentification, avec leurs conventions. Nest se place entre les deux.

## Ce que node:http laisse à écrire

Un serveur écrit avec `node:http` seul fait tout lui-même : des `if` pour les **routes**, les événements `data` et `end` pour **lire le corps**, `readFile` et le bon `Content-Type` pour les **fichiers statiques**, des chaînes de texte pour les **pages HTML**, et des conditions pour **valider** ce qui arrive.

```scene
lesson: assets/frameworks.scene.json
step: native
```

Ce code n'est pas difficile, mais il revient dans chaque projet, et chaque oubli (un `res.end`, une branche 404, un `JSON.parse` sans `try`) laisse une requête sans réponse ou fait tomber le serveur. C'est ce code répété qu'un framework prend en charge.

## Express et Connect : la chaîne de middlewares

**Express** naît en 2009, l'année de Node.js. En 2010, **Connect** propose une idée simple : découper le traitement d'une requête en **middlewares**, des fonctions `(req, res, next)` appelées l'une après l'autre. Chacune fait sa part (écrire un journal, lire le corps, vérifier une session), puis appelle `next()` pour passer la main. La version 1.0 d'Express, fin 2010, est reconstruite sur Connect : elle y ajoute des routes (`app.get`, `app.post`), des vues et des raccourcis comme `res.json`.

```scene
lesson: assets/frameworks.scene.json
step: middleware
```

La même route `POST /livres` qu'à la main, avec Express 5 (`express.json()` est le middleware qui lit le corps JSON) :

```javascript
import express from "express";

const app = express();
app.use(express.json());
app.post("/livres", (req, res) => res.status(201).json({ recu: req.body.titre }));
app.listen(3048);
```

Express est resté le framework web Node le plus installé. Sa version 4 date de 2014 ; **Express 5** est sorti en septembre 2024, avec Node.js 18 au minimum et la prise en charge des fonctions `async`.

## Micro-frameworks ou frameworks complets

Après Express, les frameworks partent dans deux directions opposées : un cœur plus petit encore, ou tout le projet livré d'avance. **Koa** (2013), écrit par l'équipe d'Express, garde l'idée des middlewares, sans rien d'autre : même le routeur est un paquet à part, `@koa/router`. Koa 1 écrivait ses middlewares avec des générateurs ; les fonctions `async` arrivent avec Koa 2, en 2017. **Fastify** (2016, version 1.0 en 2018) vise la vitesse et **valide** les requêtes par un schéma JSON déclaré avec la route. À l'autre bout, **LoopBack** (2013, réécrit en 2017) et **AdonisJS** (2015) sont des frameworks **complets** : modèles et base de données, validation, authentification, commandes pour générer le code.

```scene
lesson: assets/frameworks.scene.json
step: families
```

Avec Fastify, le schéma suffit à refuser un corps sans titre, sans une ligne de `if` :

```javascript
import Fastify from "fastify";

const app = Fastify();
app.post("/livres", {
  schema: { body: { type: "object", required: ["titre"], properties: { titre: { type: "string" } } } },
}, async (req, reply) => reply.code(201).send({ recu: req.body.titre }));
await app.listen({ port: 3048 });
```

Un `POST` avec le corps `{}` reçoit `400 Bad Request` et le message `body must have required property 'titre'`. Le même corps envoyé au serveur Express plus haut est accepté : la validation, là, reste à écrire. Koa, lui, place la requête et la réponse dans un seul objet, `ctx` : une route s'écrit `router.get("/livres", (ctx) => { ctx.body = livres; })`.

## Nest (2017) : une structure posée sur Express ou Fastify

**Nest** ne remplace pas Express : il l'utilise par défaut comme couche HTTP, et peut utiliser Fastify à la place. Ce qu'il ajoute, c'est une **organisation** du code : des **modules**, des **contrôleurs** pour les routes, des **services** fournis par **injection de dépendances**, en TypeScript avec des décorateurs. Il prend en charge plus qu'Express, moins qu'AdonisJS, et cible les gros projets et les équipes.

```scene
lesson: assets/frameworks.scene.json
step: nest
```

Pour situer chacun, d'après la date de leur première publication sur npm :

| Framework | Année | Famille | Pris en charge en plus des routes |
|---|---|---|---|
| Express | 2009 | micro | middlewares, vues, fichiers statiques |
| Koa | 2013 | micro | middlewares `async` depuis Koa 2 (2017) ; le reste en paquets |
| Fastify | 2016 | micro | validation par schéma, journal, extensions |
| Nest | 2017 | structure, sur Express ou Fastify | modules, injection de dépendances, TypeScript |
| LoopBack | 2013 | complet | modèles, base de données, API décrite |
| AdonisJS | 2015 | complet | base de données, validation, authentification, vues |

> 📖 [Express](https://expressjs.com/fr/) · [Passer à Express 5](https://expressjs.com/en/guide/migrating-5.html) · [Koa](https://koajs.com/) · [Fastify, validation](https://fastify.dev/docs/latest/Reference/Validation-and-Serialization/) · [Nest, la couche HTTP](https://docs.nestjs.com/first-steps#platform) · [LoopBack](https://loopback.io/doc/en/lb4/) · [AdonisJS](https://docs.adonisjs.com/)

## Quatre questions sur les frameworks

```quiz
title: "Les frameworks web de Node"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Qu'est-ce qu'un middleware, dans Connect ou Express ?"
    answers:
      - "Un serveur placé entre le client et Node"
      - "Une fonction (req, res, next) qui fait sa part du traitement, puis passe la main avec next()"
      - "Un paquet npm qui remplace node:http"
    correct: 2
    explanation: "Les middlewares sont appelés l'un après l'autre pour chaque requête. Express les exécute au-dessus de node:http, qu'il ne remplace pas."
  - prompt: "Quelle différence entre Express et AdonisJS ?"
    answers:
      - "Express est un micro-framework : routes et middlewares ; AdonisJS est complet : base de données, validation, authentification"
      - "AdonisJS est plus ancien qu'Express"
      - "Express ne fonctionne qu'avec TypeScript"
    correct: 1
    explanation: "Express laisse choisir les briques ; AdonisJS les livre avec ses conventions. Express date de 2009, AdonisJS de 2015."
  - prompt: "Un POST au corps {} arrive sur la route Fastify du bit, qui déclare un schéma avec titre obligatoire. Que se passe-t-il ?"
    answers:
      - "La route reçoit req.body.titre undefined"
      - "Fastify répond 400 avant d'appeler la route"
      - "Le serveur s'arrête"
    correct: 2
    explanation: "Fastify valide le corps avec le schéma déclaré et répond 400 Bad Request, body must have required property 'titre'."
  - prompt: "Qu'est-ce que Nest utilise pour la couche HTTP ?"
    answers:
      - "Son propre serveur, sans node:http"
      - "Express par défaut, ou Fastify"
      - "Koa uniquement"
    correct: 2
    explanation: "Nest structure le code (modules, contrôleurs, injection de dépendances) et confie le HTTP à Express ou à Fastify, posés sur node:http."
```

## Récap

- Tous les frameworks web de Node sont écrits **au-dessus de `node:http`** ; ils prennent en charge le code répété : routes, lecture du corps, fichiers statiques, vues, validation.
- **Express** (2009), rebâti sur **Connect** en 2010 : une chaîne de **middlewares** `(req, res, next)` ; Express 5 depuis 2024.
- **Micro-frameworks** : Express, **Koa** (2013, cœur minuscule, middlewares `async` depuis Koa 2), **Fastify** (2016, vitesse, **validation par schéma**).
- **Frameworks complets** : **LoopBack** (2013) et **AdonisJS** (2015), base de données et conventions comprises.
- **Nest** (2017) structure un projet en modules et contrôleurs, posé sur Express ou Fastify.

Pour aller plus loin, avec Express : [Express : routes, middlewares, vues et formulaires](https://byte-layers.com/fr/bits/express-basics).

```ack
J'ai compris
```
