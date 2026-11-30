---
title: "Un front sans framework pour l'API des emprunts"
description: "Lab pas à pas : un front en JavaScript sans framework, servi sur le port 3053, qui consomme l'API des emprunts du port 3052 : afficher la liste avec fetch, régler et déboguer CORS dans les DevTools, montrer le chargement et les erreurs, créer, modifier et supprimer, filtrer ; puis brancher votre propre API Express ou NestJS."
tags:
  - lab
  - javascript
  - fetch
  - cors
  - frontend
  - api
difficulty: intermediate
duration: 150
introTitle: "Le lab"
requires: "0.13.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Écrire un front en JavaScript sans framework qui consomme une API sur un autre port."
  goal_verbs: [implement, connect, run, debug]
  level: intermediate
  profile: [learner, professional]
  knows: ["JavaScript dans le navigateur : sélectionner un élément, créer des éléments, écouter un événement", "async, await et fetch", "les verbes et codes d'une API REST", "Node.js et npm pour lancer un projet", "ouvrir les outils de développement du navigateur"]
  subject: ["consommer une API REST depuis une page servie sur une autre origine", "afficher une liste avec fetch et le DOM", "CORS : lire l'erreur dans la console et l'onglet Réseau, régler l'API", "états de chargement et d'erreur", "POST, PUT et DELETE avec fetch et un corps JSON", "filtrer une liste côté client", "brancher une autre API"]
  scaffold: kit
  scaffold_reason: "L'objectif est le front : l'API est fournie toute prête, pour que ce lab se suive sans avoir fait les labs d'API, et la page HTML et sa feuille de style sont données, pour que l'effort porte sur le JavaScript qui parle à l'API. Le kit est visité à la première étape ; ceux qui ont écrit l'API Express ou NestJS la branchent à la fin."
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Une bibliothèque a une API pour ses **emprunts** de livres ; il lui manque une page pour s'en servir. Dans ce lab, vous écrivez ce **front**, en JavaScript **sans framework** : une page servie sur `http://localhost:3053`, qui appelle l'API de `http://localhost:3052` avec `fetch`. Deux ports, donc deux **origines** : le navigateur va s'en mêler, et vous apprendrez à lire ce qu'il dit.

Voici la page à la fin du lab : un formulaire pour ajouter un emprunt, des onglets pour filtrer, un tableau où l'on coche « Rendu » et où l'on supprime, et une ligne de résumé. Les emprunts en retard ont une barre rouge.

```gallery
- src: assets/front-final.png
  caption: "La page finale, servie sur le port 3053 : cinq emprunts lus depuis l'API du port 3052, dont deux en retard."
```

L'API est **fournie**, prête à lancer : vous n'écrivez que le front. Elle expose une ressource, `/loans` :

| Requête | Réponse |
|---|---|
| `GET /loans` | `200` et le tableau des emprunts |
| `POST /loans` | `201` et l'emprunt créé, ou `400` avec `{ "error", "issues": [{ "field", "message" }] }` |
| `PUT /loans/:id` | `200` et l'emprunt remplacé, `400` ou `404` |
| `DELETE /loans/:id` | `204` sans corps, ou `404` |

Un emprunt : `{ "id": 3, "title": "Dune", "borrower": "Karim", "dueDate": "2099-12-15", "returned": false }`.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Récupérer le kit, lancer l'API et servir la page | support |
| 02 | Afficher la liste, et déboguer l'erreur CORS | objectif |
| 03 | Montrer le chargement et les erreurs | objectif |
| 04 | Ajouter un emprunt avec le formulaire | objectif |
| 05 | Marquer rendu, supprimer | objectif |
| 06 | Filtrer et résumer, moins guidé | objectif |
| 07 | Brancher votre propre API, moins guidé | objectif |
| 08 | Récap et nettoyage | lecture |

Chaque « À écrire » donne le mot-clé de l'outil et le lien vers sa documentation, puis un indice et la solution en recours. **Ce qui est nouveau est guidé, ce qui se répète est à vous** : les étapes 06 et 07 le sont moins.

**Niveau** : intermédiaire. Vous savez manipuler le DOM en JavaScript (`querySelector`, `createElement`), ce qu'enseigne le bit [Le DOM : la page vue par JavaScript](https://byte-layers.com/fr/bits/dom), écouter un événement (`addEventListener`), qu'enseigne [Les événements : réagir aux actions du visiteur](https://byte-layers.com/fr/bits/dom-events), et appeler une API avec `fetch` et `await`, ce qu'enseigne le bit [Appeler une API depuis une page : créer, modifier, supprimer](https://byte-layers.com/fr/bits/frontend-consumes-api). Le bit [CORS : une page qui appelle une API d'une autre origine](https://byte-layers.com/fr/bits/cors) explique le mécanisme que l'étape 02 vous fait rencontrer.

**Ce qu'il faut** :

- **Node.js 24 (LTS)** et npm, pour l'API et le petit serveur de la page ; testé avec Node 24.18 ;
- **Git**, pour récupérer le kit ;
- un navigateur avec ses outils de développement : Chrome, Edge ou Firefox ;
- un terminal où garder trois onglets ouverts (l'API, la page, vos commandes), et un éditeur de code.

Les fichiers du lab vivent dans `~/byte-layers/node/front-vanilla`. L'API écoute sur le port **3052**, la page sur le port **3053**.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.
