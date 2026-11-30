---
title: "Une API CRUD avec Express, brique par brique"
description: "Lab pas à pas : une API REST d'emprunts de livres écrite avec Express 5, en ajoutant une dépendance à chaque besoin : la couche d'accès aux données écrite à la main, les routes CRUD, la validation avec zod, CORS, un journal des requêtes, le lint avec ESLint et des tests avec node:test. À la fin, un tableau de tout ce qu'il a fallu choisir et assembler."
tags:
  - lab
  - nodejs
  - express
  - api
  - rest
difficulty: intermediate
duration: 180
introTitle: "Le lab"
requires: "0.13.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Construire une API CRUD avec Express en ajoutant soi-même chaque brique : validation, CORS, journal, accès aux données."
  goal_verbs: [install, implement, configure, run, test]
  level: intermediate
  profile: [learner, professional]
  knows: ["Node.js 24 et npm : package.json, dépendances, scripts, modules ES", "Express : routes, middlewares, express.json()", "async et await", "les ressources, verbes et codes d'une API REST", "curl dans un terminal"]
  subject: ["API CRUD avec Express 5 et express.Router", "couche d'accès aux données (repository) sur un fichier JSON", "validation d'un corps avec zod", "middleware d'erreurs", "CORS avec le paquet cors", "journal des requêtes avec morgan", "lint avec ESLint", "tests avec node:test et fetch"]
  scaffold: from-scratch
  scaffold_reason: "Le but est de sentir ce qu'Express laisse à votre charge : partir d'un dossier vide et ajouter une dépendance par besoin rend chaque choix visible. Le public connaît déjà Express et npm ; seules la lecture du fichier de données et la structure de départ du repository sont données en référence, pour que l'effort porte sur les routes, la validation et l'assemblage."
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Une bibliothèque veut une API pour ses **emprunts** de livres : les lister, en créer, les marquer rendus, les supprimer. Dans ce lab, vous l'écrivez avec **Express 5**, à partir d'un dossier vide. Express sait router une requête et lire un corps JSON, et c'est presque tout : la validation, CORS, le journal, le lint, les tests et l'accès aux données, c'est vous qui les choisissez et les branchez, **une dépendance par besoin**. Le dernier écran fait le compte de ce que vous avez dû assembler.

Un emprunt, en JSON :

```json
{ "id": 3, "title": "Dune", "borrower": "Karim", "dueDate": "2026-12-15", "returned": false }
```

Voici l'API à la fin du lab : une ressource, cinq routes.

| Requête | Réponse |
|---|---|
| `GET /loans` | `200` et le tableau des emprunts |
| `GET /loans/:id` | `200` et l'emprunt, ou `404` |
| `POST /loans` | `201`, l'emprunt créé et l'en-tête `Location`, ou `400` si le corps est invalide |
| `PUT /loans/:id` | `200` et l'emprunt remplacé, `400` ou `404` |
| `DELETE /loans/:id` | `204` sans corps, ou `404` |

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Créer le projet, démarrer un premier serveur Express | support, puis objectif |
| 02 | Écrire la couche d'accès aux données, sur un fichier JSON | objectif |
| 03 | Écrire les cinq routes CRUD avec `express.Router` | objectif |
| 04 | Valider les corps avec zod, répondre les erreurs en JSON | objectif |
| 05 | Ajouter CORS et un journal des requêtes | objectif |
| 06 | Ajouter le lint avec ESLint | objectif |
| 07 | Écrire trois tests avec `node:test`, moins guidé | objectif |
| 08 | Faire le bilan : ce qu'il a fallu choisir et assembler | lecture |

Le guidage suit une règle : **ce qui est nouveau est guidé, ce qui se répète est à vous**. Chaque « À écrire » donne le mot-clé de l'outil et le lien vers sa documentation, puis un indice et la solution en recours. L'étape 07 est volontairement moins guidée.

**Niveau** : intermédiaire. Vous connaissez Node.js et npm, Express (routes, middlewares, `express.json()`), qu'enseigne le bit [Express : routes, middlewares, vues et formulaires](https://byte-layers.com/fr/bits/express-basics), `async` / `await`, et les verbes et codes d'une API REST, qu'enseigne le bit [Une API REST : ressources, verbes et codes de réponse](https://byte-layers.com/fr/bits/rest-api). Pour tester sans front : [Tester une API : curl, Bruno ou Postman, fichiers .http](https://byte-layers.com/fr/bits/api-clients).

**Ce qu'il faut** :

- **Node.js 24 (LTS)** et npm ; testé avec Node 24.18 ;
- un terminal où garder deux onglets ouverts (un pour le serveur, un pour vos commandes), et `curl` ;
- un éditeur de code, par exemple VS Code.

Les fichiers du lab vivent dans `~/byte-layers/node/loans-express`. La dernière étape dit comment tout supprimer. L'API écoute sur le port **3050**.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.

> 💡 **Une API finie, sans aucune dépendance.** Le dépôt [todo-api](https://github.com/byte-layers/todo-api) montre l'autre extrême : une API complète écrite avec le seul module `http` de Node. Comparez-la à la vôtre à la fin du lab.
