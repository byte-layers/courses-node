---
title: "La même API avec NestJS"
description: "Lab pas à pas : l'API REST des emprunts de livres refaite avec NestJS 12, mêmes routes et même ressource que le lab Express : projet et ressource générés par la CLI, validation par DTO et ValidationPipe, service et contrôleur, CORS et journal, documentation Swagger, lint et tests e2e. À la fin, la comparaison point par point avec Express."
tags:
  - lab
  - nodejs
  - nestjs
  - api
  - rest
  - swagger
difficulty: intermediate
duration: 180
introTitle: "Le lab"
requires: "0.13.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Refaire la même API avec NestJS et comparer ce que le framework apporte et impose."
  goal_verbs: [create, implement, configure, run, test]
  level: intermediate
  profile: [learner, professional]
  knows: ["Node.js 24 et npm", "TypeScript : types, classes, imports", "les ressources, verbes et codes d'une API REST", "Express : routes et middlewares", "curl dans un terminal"]
  subject: ["projet NestJS 12 créé avec la CLI", "ressource générée : module, contrôleur, service, DTO", "validation avec class-validator et ValidationPipe", "pipes de paramètres et exceptions HTTP", "CORS et middleware de journal", "documentation OpenAPI avec @nestjs/swagger et son plugin", "lint avec oxlint et tests e2e avec Vitest et supertest", "comparaison point par point avec Express"]
  scaffold: from-scratch
  scaffold_reason: "La comparaison avec Express n'a de sens que si l'on voit ce que la CLI génère et ce qu'on écrit soi-même : on part d'un dossier vide, la CLI pose le squelette, et chaque brique (DTO, service, contrôleur, CORS, journal, Swagger, tests) est écrite par vous. La lecture et l'écriture du fichier de données, identiques au lab Express, sont données dans le squelette du service."
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Une bibliothèque veut une API pour ses **emprunts** de livres : les lister, en créer, les marquer rendus, les supprimer. Ce lab l'écrit avec **NestJS**, un framework qui tourne au-dessus d'Express et impose une structure : des **modules**, des **contrôleurs** qui reçoivent les requêtes, des **services** qui portent la logique, et des **décorateurs** (`@Get()`, `@Body()`…) qui relient le tout. C'est la même API, avec les mêmes routes, que le lab [Une API CRUD avec Express, brique par brique](https://byte-layers.com/fr/labs/express-api-lab) : si vous l'avez fait, la dernière étape compare les deux point par point ; sinon, ce lab se suit seul.

Un emprunt, en JSON :

```json
{ "id": 3, "title": "Dune", "borrower": "Karim", "dueDate": "2026-12-15", "returned": false }
```

Voici l'API à la fin du lab : une ressource, cinq routes, plus sa documentation.

| Requête | Réponse |
|---|---|
| `GET /loans` | `200` et le tableau des emprunts |
| `GET /loans/:id` | `200` et l'emprunt, `400` si l'identifiant n'est pas un nombre, `404` s'il n'existe pas |
| `POST /loans` | `201` et l'emprunt créé, ou `400` si le corps est invalide |
| `PUT /loans/:id` | `200` et l'emprunt remplacé, `400` ou `404` |
| `DELETE /loans/:id` | `204` sans corps, ou `404` |
| `GET /api` | la documentation Swagger, générée depuis le code |

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Créer le projet avec la CLI de Nest, le démarrer | support, puis objectif |
| 02 | Générer la ressource `loans`, écrire la route de santé | objectif |
| 03 | Valider les corps avec un DTO et `ValidationPipe` | objectif |
| 04 | Écrire le service et le contrôleur | objectif |
| 05 | Ajouter CORS et un journal des requêtes | objectif |
| 06 | Documenter l'API avec Swagger | objectif |
| 07 | Lint et tests e2e, moins guidé | objectif |
| 08 | Comparer avec Express, point par point | lecture |

Le guidage suit une règle : **ce qui est nouveau est guidé, ce qui se répète est à vous**. Chaque « À écrire » donne le mot-clé de l'outil et le lien vers sa documentation, puis un indice et la solution en recours. L'étape 07 est volontairement moins guidée.

**Niveau** : intermédiaire. Vous connaissez Node.js et npm, les bases de **TypeScript** (types, classes), dont le bit [TypeScript lancé par Node : des types effacés, pas vérifiés](https://byte-layers.com/fr/bits/node-typescript) donne l'essentiel, et les verbes et codes d'une API REST, qu'enseigne le bit [Une API REST : ressources, verbes et codes de réponse](https://byte-layers.com/fr/bits/rest-api). Le bit [NestJS : modules, contrôleurs, services et injection](https://byte-layers.com/fr/bits/nestjs-intro) présente les idées de Nest en dix minutes ; il est conseillé avant ce lab.

**Ce qu'il faut** :

- **Node.js 24 (LTS)** et npm ; les générateurs de la CLI de Nest 12 demandent Node 24.15 ou plus (ou 22.22.3) ; testé avec Node 24.18 ;
- un terminal où garder deux onglets ouverts (un pour le serveur, un pour vos commandes), et `curl` ;
- un éditeur de code, par exemple VS Code ;
- un navigateur, pour la documentation Swagger.

Les fichiers du lab vivent dans `~/byte-layers/node/loans-nest`. La dernière étape dit comment tout supprimer. L'API écoute sur le port **3051**.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.
