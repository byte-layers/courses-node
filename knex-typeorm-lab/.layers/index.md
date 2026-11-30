---
title: "Le même repository avec Knex puis TypeORM"
description: "Lab pas à pas : un repository de livres et d'emprunts écrit avec node:sqlite est donné, avec un programme qui contrôle son contrat. Vous le réécrivez avec le query builder Knex (configuration, migration, seed), puis avec l'ORM TypeORM (entités EntitySchema en JavaScript, migration générée), vous comptez les requêtes d'un N+1 dans le journal, et vous comparez les trois versions. En option, Knex sur PostgreSQL dans Docker."
tags:
  - lab
  - nodejs
  - database
  - knex
  - typeorm
difficulty: intermediate
duration: 120
introTitle: "Le lab"
requires: "0.10.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Refaire le même repository avec Knex puis avec TypeORM, migrations comprises, et comparer."
  goal_verbs: [install, configure, implement, run]
  level: intermediate
  profile: [learner, professional]
  knows: ["Node.js 24 et npm : package.json, dépendances, modules ES", "async et await", "écrire un repository avec node:sqlite", "le principe des migrations de schéma", "lire une requête SQL avec jointure"]
  subject: ["Knex : knexfile, migrations, seeds, query builder", "TypeORM : DataSource, EntitySchema, relations, migration générée, repository", "driver better-sqlite3", "problème N+1 et journal des requêtes", "comparaison driver, query builder, ORM"]
  scaffold: kit
  scaffold_reason: "Le sujet est la comparaison : le repository node:sqlite et le programme qui contrôle son contrat sont donnés, pour que les deux réécritures se mesurent au même étalon. L'effort porte sur l'installation, la configuration et le code de Knex et de TypeORM."
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un repository de livres et d'emprunts, écrit avec `node:sqlite`, vous est donné : du SQL en texte, des requêtes préparées. Dans ce lab, vous le réécrivez **deux fois**, sans changer son contrat : avec **Knex**, un query builder, puis avec **TypeORM**, un ORM, migrations comprises. Un même programme, `check-repository.js`, contrôle les trois versions. Vous comptez ensuite, dans le journal de TypeORM, les requêtes d'un **N+1**, et vous comparez ce que chaque version vous a fait écrire.

Le contrat du repository :

| Opération | Ce qu'elle rend |
|---|---|
| `findAll()` | les livres `{ id, title, author }`, triés par titre |
| `findById(id)` | le livre, ou `null` |
| `searchByTitle(text)` | les livres dont le titre contient `text`, triés par titre |
| `create({ title, author })` | le livre créé, avec son `id` |
| `lend(bookId, borrower)` | l'emprunt `{ id, bookId, borrower, loanedAt }`, à la date du jour |
| `listLoans()` | les emprunts `{ id, borrower, loanedAt, title }`, avec le titre du livre |
| `close()` | ferme la connexion |

Toutes les opérations sont `async` : Knex et TypeORM rendent des promesses, et le contrat est le même pour les trois.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Créer le projet, poser le kit et lancer le contrôle sur la version `node:sqlite` | support |
| 02 | Installer et configurer Knex, écrire sa migration, son seed et le repository | objectif |
| 03 | Installer TypeORM, décrire les entités et la DataSource, générer la migration, écrire le repository, compter un N+1 | objectif |
| 04 | Comparer les trois versions et choisir l'outil pour trois situations (quiz noté) ; en option, Knex sur PostgreSQL | objectif, puis option |

Chaque « À écrire » donne le lien vers la documentation, puis un indice et la solution en recours. Le repository TypeORM, à l'étape 03, est moins guidé.

**Niveau** : intermédiaire. Vous savez écrire un repository avec `node:sqlite` et vous connaissez le principe des migrations de schéma. Pour les revoir : [Organiser l'accès aux données](https://byte-layers.com/fr/bits/data-access-layer), [Faire évoluer un schéma : les migrations](https://byte-layers.com/fr/bits/db-migrations), et pour ce que cachent Knex et TypeORM, [Query builder et ORM](https://byte-layers.com/fr/bits/query-builder-orm).

**Ce qu'il faut** :

- **Node.js 24 (LTS)** et npm, avec un accès au registre npm ; testé avec Node 24.18, Knex 3.3, TypeORM 1.1 et better-sqlite3 12.11 ;
- un terminal, et un éditeur de code, par exemple VS Code ;
- pour l'option PostgreSQL seulement : Docker, et le port **3032** libre.

Les fichiers du lab vivent dans `~/byte-layers/node/orm-lab`. La fin de l'étape 04 dit comment tout supprimer.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.
