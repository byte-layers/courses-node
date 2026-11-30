---
title: "Un outil de migrations écrit à la main"
description: "Lab pas à pas : écrire en Node.js un petit outil de migrations de schéma, avec node:sqlite. Des fichiers SQL numérotés, une table qui note ce qui est appliqué, une transaction par migration ; faire évoluer le schéma, voir une migration ratée s'annuler, puis modifier une migration passée, constater que les bases divergent, et ajouter une empreinte SHA-256 qui le détecte."
tags:
  - lab
  - nodejs
  - database
  - sqlite
  - migrations
difficulty: intermediate
duration: 75
introTitle: "Le lab"
requires: "0.10.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Écrire un petit outil de migrations à la main, faire évoluer un schéma, et constater ce qui casse quand on modifie une migration passée."
  goal_verbs: [implement, run, observe]
  level: intermediate
  profile: [learner, professional]
  knows: ["Node.js 24 et npm : package.json, modules ES", "node:sqlite : DatabaseSync, exec, prepare", "lire et écrire CREATE TABLE et ALTER TABLE", "un terminal"]
  subject: ["migration de schéma", "table de suivi des migrations", "transaction : BEGIN, COMMIT, ROLLBACK", "ordre des migrations", "migration modifiée et bases qui divergent", "empreinte SHA-256 (checksum)"]
  scaffold: from-scratch
  scaffold_reason: "Un outil de migrations tient en une quarantaine de lignes : l'écrire soi-même montre qu'il n'y a pas de magie, et rend lisible ce que font Flyway, Knex ou TypeORM. Seules les deux premières migrations et la migration ratée sont données, pour que l'effort porte sur l'outil, la migration à ajouter et l'empreinte."
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

La bibliothèque de l'exemple garde ses livres et ses emprunts dans SQLite, et son schéma va évoluer : un ISBN pour les livres, une date de retour pour les emprunts. Dans ce lab, vous écrivez l'outil qui fait évoluer ce schéma : **`migrate.js`**, une quarantaine de lignes avec `node:sqlite`. Il applique, dans l'ordre et une seule fois, les fichiers SQL numérotés d'un dossier `migrations/`. Puis vous faites ce qu'il ne faut pas faire, modifier une migration déjà appliquée, et vous voyez ce qui casse.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Créer les deux premières migrations, écrire `migrate.js` et le lancer | support, puis objectif |
| 02 | Ajouter une migration, puis voir une migration ratée s'annuler | objectif |
| 03 | Modifier une migration passée, voir les bases diverger, ajouter une empreinte qui le détecte | objectif |

Chaque « À écrire » donne le lien vers la documentation, puis un indice et la solution en recours. La migration de l'étape 02 est à vous, sans squelette.

**Niveau** : intermédiaire. Vous savez écrire un script Node.js en modules ES, utiliser `node:sqlite` (`DatabaseSync`, `exec`, `prepare`) et lire `CREATE TABLE` et `ALTER TABLE`. Le principe des migrations est dans le bit [Faire évoluer un schéma : les migrations](https://byte-layers.com/fr/bits/db-migrations) ; `node:sqlite` dans [SQLite dans Node](https://byte-layers.com/fr/bits/node-sqlite).

**Ce qu'il faut** :

- **Node.js 24 (LTS)** ; testé avec Node 24.18, sans aucun paquet npm ;
- un terminal, et un éditeur de code, par exemple VS Code.

Les fichiers du lab vivent dans `~/byte-layers/node/migrations-lab`. La fin de l'étape 03 dit comment tout supprimer.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.
