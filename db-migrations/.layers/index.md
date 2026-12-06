---
title: "Faire évoluer un schéma : les migrations"
description: "Le code change, et le schéma de la base doit suivre, sur chaque poste et chaque serveur. Le principe des migrations : des scripts numérotés, appliqués dans l'ordre, et une table qui note ce qui est déjà fait ; pourquoi on ne modifie jamais une migration passée ; puis les outils qui font la même chose : indépendants du langage (Flyway, Liquibase), d'un projet Node (Knex, TypeORM, Prisma) ou intégrés à un framework (Laravel)."
tags:
  - bit
  - nodejs
  - database
  - sql
difficulty: intermediate
duration: 15
requires: "0.10.0"
contract:
  goal: "Comprendre le principe des migrations de schéma et ce que font les outils qui les gèrent."
  level: intermediate
  profile: [learner, professional]
  knows: ["lire une requête SQL simple, dont CREATE TABLE et ALTER TABLE", "écrire et lancer un script Node.js"]
  subject: ["schéma de base", "migration", "table de suivi des migrations", "empreinte (checksum)", "transaction", "Flyway", "Liquibase", "migrations Knex, TypeORM et Prisma", "migrations intégrées à un framework (Laravel)"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Une application vit : une colonne s'ajoute, une table se découpe, un index devient nécessaire. Le **schéma** de la base (ses tables, colonnes, index) doit suivre le code, sur votre poste, sur celui de vos collègues, en recette et en production. Les **migrations** font ce travail : vous verrez leur principe, la règle qui ne souffre pas d'exception, et les outils qui les gèrent.

**Prérequis** : lire une requête SQL simple, dont `CREATE TABLE` et `ALTER TABLE`. Le principe vaut pour toute base SQL ; le lab [Un outil de migrations écrit à la main](https://byte-layers.com/fr/labs/db-migrations-lab) l'applique avec [SQLite dans Node](https://byte-layers.com/fr/bits/node-sqlite).

# Faire évoluer un schéma

L'exemple garde la bibliothèque : une table `books`, une table `loans`. La version 2 de l'application ajoute un ISBN aux livres, la version 3 la date de retour des emprunts.

## Le code change, les bases ne suivent pas toutes

Ajouter la colonne à la main, sur sa base, est rapide. Le problème arrive avec les autres bases, qui n'ont pas reçu la commande.

```scene
lesson: assets/migrations.scene.json
step: drift
```

Chaque base qui a reçu des commandes à la main est dans un état que personne ne connaît. Le code, lui, est versionné dans Git : il faut que l'**évolution du schéma** le soit aussi, et qu'elle s'applique partout de la même façon.

## Des scripts numérotés, et une table qui note ce qui est fait

Une **migration** est un script qui fait passer le schéma d'un état au suivant. On les range dans un dossier, numérotées, et on ne fait jamais évoluer le schéma autrement :

```text
migrations/
  001-create.sql            CREATE TABLE books …, CREATE TABLE loans …
  002-add-isbn.sql          ALTER TABLE books ADD COLUMN isbn TEXT;
  003-add-returned-at.sql   ALTER TABLE loans ADD COLUMN returned_at TEXT;
```

Un petit programme les applique. Il garde dans la base elle-même une **table de suivi**, qui note chaque fichier appliqué, et n'applique que ceux qu'elle n'a pas encore notés.

```scene
lesson: assets/migrations.scene.json
step: principle
```

Chaque migration passe dans une **transaction** : si une instruction échoue, rien du fichier n'est appliqué ni noté. SQLite et PostgreSQL annulent aussi les `CREATE` et `ALTER` d'une transaction ; MySQL non, qui valide chaque changement de schéma aussitôt. Sur une base neuve, le même programme rejoue tout, dans l'ordre : c'est ainsi qu'un nouveau collègue obtient le bon schéma en une commande.

## Une migration passée ne se modifie pas : on en écrit une nouvelle

Une fois qu'une migration est appliquée quelque part, son fichier est figé. Si vous le modifiez, un outil qui ne note que les noms dit « déjà fait » : la modification ne s'applique **que sur les bases neuves**. Un outil qui note une empreinte, lui, refuse.

```scene
lesson: assets/migrations.scene.json
step: never-edit
```

Pour repérer un fichier modifié, la table note une **empreinte** (*checksum*) du contenu de chaque fichier, par exemple son SHA-256 ; un fichier dont l'empreinte a changé est refusé. Le bon geste est toujours le même : remettre le fichier tel qu'il était et écrire une **nouvelle** migration. Seule exception, une migration jamais partagée, encore sur votre seul poste.

> 💡 **Remarque.** Beaucoup d'outils proposent aussi une migration **descendante** (`down`), qui défait la montante (`up`) : pratique sur son poste pour revenir en arrière. En production, on préfère en général corriger en avant, par une nouvelle migration : un `down` qui supprime une colonne supprime aussi ses données.

## Flyway, Knex, Prisma, Laravel… : le même mécanisme

En production, on prend en général un outil existant plutôt qu'un script maison. Ces outils forment trois familles : ceux qui ne dépendent pas du langage (Flyway, Liquibase), ceux d'un projet Node (Knex, TypeORM, Prisma), et ceux **intégrés à un framework**, comme Laravel en PHP. Tous reprennent le mécanisme des sections précédentes. Voici trois d'entre eux côte à côte, et ce que chacun fait d'une migration modifiée après coup.

```scene
lesson: assets/migrations-2d.scene.json
step: tools
```

Le tableau compare leurs migrations, leur table de suivi, et ce qu'ils font d'un fichier modifié. La liste n'est **pas exhaustive** : chaque langage a les siens (Django en Python, Rails en Ruby…).

| Outil | Famille | Les migrations | La table de suivi | Fichier modifié |
|---|---|---|---|---|
| **Flyway** | indépendant de la techno (Java, se lance en ligne de commande) | `V1__create.sql`, `V2__add_isbn.sql` | `flyway_schema_history` | refusé : checksum différent |
| **Liquibase** | indépendant de la techno | des *changesets* en SQL, XML, YAML | `DATABASECHANGELOG` | refusé : checksum différent |
| **Knex** | Node, query builder | `20261130093000_create_books.mjs`, `up` / `down` en JavaScript | `knex_migrations` | **pas vu** : Knex note le nom, le lot et la date, pas d'empreinte |
| **TypeORM** | Node, ORM | des classes `up` / `down`, **générées** depuis les entités (ou créées vides) | `migrations` | **pas vu** : TypeORM note le nom et l'horodatage, pas d'empreinte |
| **Prisma** | Node, ORM | des fichiers `migration.sql`, **générés** depuis `schema.prisma` par `prisma migrate dev` | `_prisma_migrations` | **signalé** par `migrate dev`, qui propose de vider la base de développement ; `migrate deploy` ne bloque pas |
| **Laravel** | framework PHP, intégré | des classes `up` / `down` dans `database/migrations`, créées par `php artisan make:migration` | `migrations` | **pas vu** : Laravel note le nom et le lot, pas d'empreinte |

Flyway et Liquibase servent quand la base est partagée par plusieurs applications, ou quand l'équipe veut un outil qui ne dépend pas du langage. Knex, TypeORM et Prisma restent dans le projet Node, avec ses commandes `npm` ; Laravel livre les siennes avec le framework (`php artisan migrate`). Avec Knex, TypeORM et Laravel, la règle « ne jamais modifier » ne repose que sur vous, et sur la relecture du code.

> 📖 [Les migrations versionnées (Flyway)](https://documentation.red-gate.com/flyway/flyway-concepts/migrations/versioned-migrations) · [La table `DATABASECHANGELOG` (Liquibase)](https://docs.liquibase.com/secure/user-guide-5-1/what-is-the-databasechangelog-table) · [Les migrations de Knex](https://knexjs.org/guide/migrations.html) · [Générer une migration (TypeORM)](https://typeorm.io/docs/migrations/generating) · [L'historique des migrations (Prisma)](https://www.prisma.io/docs/orm/prisma-migrate/understanding-prisma-migrate/migration-histories) · [Les migrations (Laravel)](https://laravel.com/docs/migrations)

## Quatre questions pour vérifier ce que vous avez retenu

```quiz
title: "Les migrations"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Comment un outil de migrations sait-il quelles migrations appliquer sur une base ?"
    answers:
      - "Il lit, dans la base elle-même, une table qui note les migrations déjà appliquées"
      - "Il compare les dates de modification des fichiers"
      - "Il rejoue toutes les migrations à chaque lancement"
    correct: 1
    explanation: "La table de suivi (migrations, flyway_schema_history, knex_migrations…) note chaque migration appliquée ; l'outil applique, dans l'ordre, celles qui n'y sont pas."
  - prompt: "Vous modifiez 002-add-isbn.sql, déjà appliqué partout, et votre outil ne note que les noms. Que se passe-t-il ?"
    answers:
      - "La modification s'applique sur toutes les bases au prochain lancement"
      - "L'outil supprime la migration 002"
      - "Rien sur les bases existantes : 002 est noté appliqué ; seules les bases neuves ont la modification"
    correct: 3
    explanation: "Les bases diffèrent alors sans que personne ne le voie. Une empreinte du fichier, comme chez Flyway ou Liquibase, le détecte ; le remède est une nouvelle migration."
  - prompt: "Pourquoi appliquer chaque migration dans une transaction ?"
    answers:
      - "Pour qu'elle s'exécute plus vite"
      - "Pour qu'une migration qui échoue à mi-chemin ne laisse ni changement à moitié fait, ni ligne dans la table de suivi"
      - "Pour pouvoir la modifier ensuite"
    correct: 2
    explanation: "Tout le fichier passe, ou rien. Attention : MySQL valide les changements de schéma aussitôt, même dans une transaction."
  - prompt: "Quel outil génère ses migrations en comparant vos définitions d'entités à la base ?"
    answers:
      - "Flyway"
      - "Liquibase, avec des fichiers V1__…sql"
      - "TypeORM"
    correct: 3
    explanation: "typeorm migration:generate compare les entités au schéma réel et écrit les ALTER nécessaires. Flyway et Knex appliquent ce que vous écrivez ; les fichiers V1__… sont ceux de Flyway."
```

## Récap

- Le **schéma** évolue avec le code : une commande lancée à la main sur une base laisse les autres dans un état inconnu.
- Une **migration** est un script numéroté ; un programme applique, dans l'ordre et en **transaction**, celles que la **table de suivi** de la base n'a pas encore notées.
- On ne **modifie jamais** une migration déjà appliquée : on en écrit une nouvelle. Une **empreinte** du fichier permet de le détecter.
- **Flyway** et **Liquibase** font la même chose pour tout langage, avec un checksum ; **Knex**, **TypeORM** et **Prisma** dans un projet Node (TypeORM et Prisma savent **générer** les migrations, Prisma garde un checksum) ; **Laravel** livre les siennes avec le framework. La liste n'est pas exhaustive.

Pour écrire votre propre outil de migrations et voir ce qui casse : [Un outil de migrations écrit à la main](https://byte-layers.com/fr/labs/db-migrations-lab).

```ack
J'ai compris
```
