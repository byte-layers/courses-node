---
title: "Query builder et ORM : ce qu'ils écrivent à votre place"
description: "Un query builder comme Knex assemble le texte SQL à partir d'appels de fonctions, dans le dialecte de chaque base ; un ORM comme TypeORM fait correspondre objets et tables, et écrit les requêtes lui-même. Ce qu'on y gagne, ce qu'on y perd : le N+1, une requête par ligne qu'on ne voit pas, et le journal des requêtes pour la relire. Prisma et Drizzle, nommés pour situer le choix."
tags:
  - bit
  - nodejs
  - database
  - sql
difficulty: intermediate
duration: 15
requires: "0.10.0"
contract:
  goal: "Savoir ce que cachent un query builder et un ORM, et ce qu'on perd à ne plus lire ses requêtes."
  level: intermediate
  profile: [learner, professional]
  knows: ["lire une requête SQL simple, dont une jointure", "le repository et le driver, vus dans Organiser l'accès aux données", "les promesses et await"]
  subject: ["query builder", "dialecte SQL", "ORM", "entité", "relation", "problème N+1", "journal des requêtes (logging)", "Knex", "TypeORM", "Prisma", "Drizzle"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un repository écrit à la main contient du SQL en texte. Deux sortes d'outils l'écrivent à votre place : le **query builder**, qui assemble la requête à partir d'appels de fonctions, et l'**ORM**, qui fait correspondre vos objets aux tables. Vous verrez ce que chacun cache, le piège classique qu'ils rendent invisible, le **N+1**, et le geste qui le fait voir.

**Prérequis** : [Organiser l'accès aux données](https://byte-layers.com/fr/bits/data-access-layer), pour le driver et le repository, et lire une jointure SQL (`JOIN … ON …`).

# Query builder et ORM

L'exemple garde la bibliothèque : une table `books` (titre, auteur), une table `loans` (un emprunt d'un livre). Le query builder est **Knex**, l'ORM est **TypeORM** : les deux se branchent sur SQLite, PostgreSQL ou MySQL.

## Le query builder : des appels de fonctions, du SQL à la fin

Le texte SQL change un peu d'une base à l'autre, et chaque valeur doit partir en paramètre. Un query builder s'en charge. Avec Knex, la recherche d'un livre par son titre s'écrit en **enchaînant** des appels :

```javascript
const books = await knex("books")
  .select("id", "title")
  .whereLike("title", `%${text}%`)
  .orderBy("title");
```

Le même code sert pour SQLite comme pour PostgreSQL.

```scene
lesson: assets/orm.scene.json
step: builder
```

Knex ne fait que produire le **texte SQL** et la **liste des valeurs**, puis les passe au driver. La saisie part en paramètre : pas d'injection, même avec le `${text}` du gabarit, qui ne construit ici que la valeur. Chaque base reçoit le SQL de son **dialecte** :

| Base | Ce que Knex envoie |
|---|---|
| SQLite | ``select `id`, `title` from `books` where `title` like ? order by `title` asc`` |
| PostgreSQL | `select "id", "title" from "books" where "title" like $1 order by "title" asc` |

`.toSQL()` montre ce couple texte et valeurs sans rien envoyer. `.toString()` affiche une requête avec les valeurs collées dedans : pratique pour lire, jamais pour exécuter. Le query builder reste **proche du SQL** : vous pensez en tables, en colonnes et en jointures, il vous épargne seulement l'écriture du texte.

## L'ORM : des objets à la place des lignes

Un **ORM** (*Object-Relational Mapping*) va plus loin. Vous décrivez des **entités**, `Book` et `Loan`, leurs champs et leurs **relations** (« un emprunt porte sur un livre »). L'ORM en déduit les tables, les colonnes et les jointures. Avec TypeORM :

```javascript
const books = dataSource.getRepository("Book");
await books.save({ title: "Dune", author: "Frank Herbert" });
const dune = await books.findOneBy({ id: 1 });
```

Entre le code et la base, l'ORM traduit dans les deux sens : des objets vers le SQL, des lignes vers des objets.

```scene
lesson: assets/orm.scene.json
step: orm
```

Le code ne manipule plus que des **objets** : l'ORM écrit l'`INSERT` et le `SELECT`, avec les valeurs en paramètres. TypeORM sait aussi **générer** les migrations en comparant les entités à la base. En échange, la requête réelle n'apparaît plus nulle part dans votre code.

## Le N+1 : une requête par ligne, sans la voir

Afficher chaque emprunt avec le titre de son livre semble anodin :

```javascript
const loans = await loanRepository.find();
for (const loan of loans) {
  loan.book = await bookRepository.findOneBy({ id: loan.bookId });
}
```

Cette boucle de trois lignes envoie bien plus de requêtes qu'elle n'en a l'air.

```scene
lesson: assets/orm.scene.json
step: n-plus-one
```

C'est le problème **N+1** : une requête pour la liste, puis **une par ligne**. Avec cinq emprunts, cela passe inaperçu ; avec mille, c'est mille et un allers-retours vers la base, pour une page. Le remède est de demander la relation **d'avance**, en une seule requête avec jointure :

```javascript
const loans = await loanRepository.find({ relations: { book: true } });
```

Le N+1 n'est pas propre aux ORM : une boucle sur un repository écrit à la main fait pareil. Mais l'ORM le rend **invisible**, surtout avec le chargement paresseux (*lazy loading*) : une relation paresseuse rend une promesse, et chaque `await loan.book` dans la boucle lance une requête, sans qu'aucun appel au repository ne se voie.

## Une requête qu'on ne lit plus : allumer le journal

Ce qu'on perd avec un ORM, c'est la **lecture** des requêtes. On la retrouve avec le **journal des requêtes** : `logging: ["query"]` dans les options de TypeORM, `debug: true` dans celles de Knex.

```scene
lesson: assets/orm.scene.json
step: unread
```

Chaque SQL envoyé s'affiche, avec des alias que vous n'auriez pas choisis. Le relire avant de livrer répond aux bonnes questions : combien de requêtes pour cette page, quelles jointures, quelles colonnes. C'est là, et pas dans le code, que se voit un N+1. Le journal ne reste pas allumé en production : il est bavard, et peut afficher des données personnelles.

## Prisma, Drizzle, TypeORM : où vit le schéma

Trois ORM dominent l'écosystème Node et TypeScript. Ce qui les distingue d'abord, c'est **où s'écrit le schéma**.

```scene
lesson: assets/orm.scene.json
step: choose
```

Le tableau compare aussi leurs requêtes et leurs migrations :

| Outil | Le schéma | Les requêtes | Les migrations |
|---|---|---|---|
| **Prisma** | un fichier `schema.prisma`, dans son propre langage | un client **généré**, typé : `prisma.book.findMany({ include: { loans: true } })` | générées depuis le schéma |
| **Drizzle** | du TypeScript : `sqliteTable("books", { … })` | une API **proche du SQL** : `db.select().from(books).where(…)` | générées depuis le schéma |
| **TypeORM** | des entités : classes à décorateurs, ou `EntitySchema` en JavaScript | des repositories (`find`, `save`) ou un query builder | générées depuis les entités |

Plus l'outil s'éloigne du SQL, plus il faut relire son journal. Bun et Deno ont aussi leurs propres accès SQLite, mais les mêmes questions se posent.

> 📖 [Le query builder de Knex](https://knexjs.org/guide/query-builder.html#select) · [Les options de chargement des relations (TypeORM)](https://typeorm.io/docs/working-with-entity-manager/find-options#basic-options) · [Les options communes d'une DataSource, dont `logging` (TypeORM)](https://typeorm.io/docs/data-source/data-source-options#common-data-source-options) · [Prisma ORM](https://www.prisma.io/docs/orm) · [Drizzle ORM](https://orm.drizzle.team/docs/overview)

## Quatre questions pour vérifier ce que vous avez retenu

```quiz
title: "Query builder et ORM"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Que fait Knex de `knex(\"books\").whereLike(\"title\", \"%dune%\")` ?"
    answers:
      - "Il cherche les livres lui-même, sans passer par la base"
      - "Il colle `%dune%` dans le texte SQL avant de l'envoyer"
      - "Il produit le texte SQL du dialecte de la base et la liste des valeurs, puis les passe au driver"
    correct: 3
    explanation: "Un query builder assemble la requête : texte SQL d'un côté, valeurs en paramètres de l'autre. Seul .toString() affiche les valeurs collées, pour la lecture."
  - prompt: "Une page liste 200 emprunts et charge le livre de chacun dans une boucle. Combien de requêtes reçoit la base ?"
    answers:
      - "201"
      - "2"
      - "1"
    correct: 1
    explanation: "Une requête pour la liste, puis une par emprunt : c'est le N+1. Demander la relation d'avance (relations: { book: true }) donne une seule requête avec jointure."
  - prompt: "Comment voir les requêtes qu'un ORM envoie vraiment ?"
    answers:
      - "En lisant le code des entités"
      - "En allumant le journal des requêtes (logging dans TypeORM, debug dans Knex)"
      - "C'est impossible, l'ORM les garde secrètes"
    correct: 2
    explanation: "Le journal affiche chaque SQL envoyé : on y compte les requêtes et on y repère les N+1, avant de livrer."
  - prompt: "Quel outil décrit le schéma dans son propre fichier, `schema.prisma`, et génère un client typé ?"
    answers:
      - "Prisma"
      - "Knex"
      - "Drizzle"
    correct: 1
    explanation: "Prisma a son langage de schéma et génère le client. Drizzle écrit le schéma en TypeScript, TypeORM en entités ; Knex n'a pas de schéma, c'est un query builder."
```

## Récap

- Un **query builder** (Knex) assemble le texte SQL à partir d'appels de fonctions, dans le **dialecte** de chaque base, avec les valeurs en paramètres.
- Un **ORM** (TypeORM, Prisma, Drizzle) fait correspondre **entités** et tables : vous manipulez des objets, il écrit les requêtes et souvent les migrations.
- Le **N+1** : une requête pour la liste, puis une par ligne. On le corrige en chargeant la relation d'avance, par une jointure.
- Ce qu'on perd, c'est la lecture des requêtes : le **journal des requêtes** la rend, et se relit avant de livrer.

Pour refaire le même repository avec Knex puis TypeORM, et compter vous-même les requêtes d'un N+1 : [Le même repository avec Knex puis TypeORM](https://byte-layers.com/fr/labs/knex-typeorm-lab).

```ack
J'ai compris
```
