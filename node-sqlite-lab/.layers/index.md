---
title: "Livres et emprunts avec node:sqlite : de la connexion au repository"
description: "Lab pas à pas : l'accès aux données d'une petite bibliothèque, écrit avec le module node:sqlite de Node 24. D'abord une connexion ouverte dans chaque fonction, puis un module de connexion unique et deux repositories ; ensuite une injection SQL provoquée pour de vrai (une apostrophe, un UNION, un DROP TABLE), puis corrigée par des requêtes paramétrées."
tags:
  - lab
  - nodejs
  - database
  - sqlite
  - security
difficulty: intermediate
duration: 90
introTitle: "Le lab"
requires: "0.10.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Écrire l'accès aux données d'une petite application avec node:sqlite, de la connexion répétée au repository, et corriger une injection SQL."
  goal_verbs: [implement, run, observe, secure]
  level: intermediate
  profile: [learner, professional]
  knows: ["Node.js 24 et npm : package.json, modules ES", "import / export", "lire et écrire une requête SQL simple : CREATE TABLE, INSERT, SELECT, JOIN", "un terminal"]
  subject: ["node:sqlite : DatabaseSync, exec, prepare, run, get, all", "connexion ouverte dans chaque fonction", "module de connexion unique, évalué une fois", "repository", "injection SQL", "requête paramétrée"]
  scaffold: from-scratch
  scaffold_reason: "L'accès aux données se comprend en l'écrivant : chaque version naît de la limite de la précédente. Seuls le schéma de la base, le script qui la crée, les programmes qui appellent votre code et les programmes vulnérables de l'étape 03 sont donnés, pour que l'effort porte sur les fonctions d'accès, les repositories et la correction de l'injection."
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Une petite bibliothèque garde ses **livres** et ses **emprunts** dans une base SQLite. Dans ce lab, vous écrivez son accès aux données avec **`node:sqlite`**, le module SQLite livré avec Node : aucun paquet à installer, aucun serveur de base à lancer. Vous commencez par la version naïve, une connexion ouverte dans chaque fonction ; vous la mesurez, puis vous la rangez dans un module de connexion unique et deux **repositories**. Enfin, vous attaquez votre propre code par **injection SQL**, et vous le corrigez.

Les deux tables :

| Table | Colonnes |
|---|---|
| `books` | `id`, `title`, `author` |
| `loans` | `id`, `book_id` (le livre emprunté), `borrower` (qui l'emprunte), `loaned_at` (la date) |

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Créer la base, écrire trois fonctions qui ouvrent chacune leur connexion, mesurer | support, puis objectif |
| 02 | Ouvrir la connexion une fois dans `db.js`, écrire les repositories des livres et des emprunts | objectif |
| 03 | Attaquer une recherche et un ajout par injection SQL, puis les corriger | objectif |

Le guidage suit une règle : **ce qui est nouveau est guidé, ce qui se répète est à vous**. Chaque « À écrire » donne le lien vers la documentation, puis un indice et la solution en recours. Le repository des emprunts, à l'étape 02, est moins guidé.

**Niveau** : intermédiaire. Vous savez écrire et lancer un script Node.js en modules ES, et lire une requête SQL simple, jointure comprise. Les notions sont dans les bits [Organiser l'accès aux données](https://byte-layers.com/fr/bits/data-access-layer), [SQLite dans Node](https://byte-layers.com/fr/bits/node-sqlite) et [Requêtes paramétrées et injection SQL](https://byte-layers.com/fr/bits/sql-parameters) ; le lab les fait pratiquer.

**Ce qu'il faut** :

- **Node.js 24 (LTS)** ; testé avec Node 24.18, sans aucun paquet npm ;
- un terminal, et un éditeur de code, par exemple VS Code.

Les fichiers du lab vivent dans `~/byte-layers/node/sqlite-lab`. La fin de l'étape 03 dit comment tout supprimer.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.
