---
title: "Organiser l'accès aux données : connexion, pool, repository"
description: "Où ouvrir la connexion à la base, et où écrire le SQL ? Une connexion par requête, puis un module de connexion unique (un module ES n'est évalué qu'une fois), un pool de connexions pour un serveur de base, un repository qui range le SQL à un seul endroit, puis le query builder et l'ORM, qui cachent chacun un étage de plus."
tags:
  - bit
  - nodejs
  - database
  - sql
difficulty: intermediate
duration: 15
requires: "0.10.0"
contract:
  goal: "Organiser l'accès aux données d'une application, de la connexion répétée au repository, puis au query builder et à l'ORM."
  level: intermediate
  profile: [learner, professional]
  knows: ["écrire et lancer un script Node.js", "import / export des modules ES", "lire une requête SQL simple"]
  subject: ["connexion à une base", "module évalué une fois (singleton)", "pool de connexions", "repository", "service (couche métier)", "query builder", "ORM", "driver"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Une application qui garde des données doit décider **où ouvrir la connexion** à la base, et **où écrire le SQL**. Vous verrez quatre façons de ranger cet accès, de la plus naïve à la plus organisée : une connexion par requête, un module de connexion unique, un pool, un repository. Puis ce que font un query builder et un ORM : chacun cache un étage de plus.

**Prérequis** : [Les modules : import et export](https://byte-layers.com/fr/bits/node-modules), pour le fonctionnement de `import`, et lire une requête SQL simple (`SELECT`, `INSERT`).

# Organiser l'accès aux données

Les exemples prennent une petite bibliothèque : des livres, et les emprunts de ces livres. Le code parle à la base par un **driver**, la bibliothèque qui envoie le SQL et rend les lignes (`node:sqlite` pour SQLite, `pg` pour PostgreSQL). La question n'est pas encore le driver, mais l'organisation autour.

## Une connexion par requête

La première version s'écrit sans réfléchir : chaque fonction **ouvre une connexion**, lance sa requête, puis la ferme.

```javascript
export function findBook(id) {
  const db = new DatabaseSync("library.db");
  const book = db.prepare("SELECT * FROM books WHERE id = ?").get(id);
  db.close();
  return book;
}
```

Trois appels de suite, à `listBooks`, `findBook` et `lendBook`, ouvrent donc trois connexions.

```scene
lesson: assets/access.scene.json
step: per-call
```

Les trois premières lignes se répètent dans chaque fonction, et une fermeture oubliée laisse une connexion ouverte. Surtout, **ouvrir coûte** : avec SQLite, ouvrir le fichier et lire son en-tête ; avec un serveur comme PostgreSQL, une connexion réseau, une authentification et un processus côté serveur, à chaque appel.

## Une connexion unique : un module évalué une fois

Pour ne payer l'ouverture qu'une fois, on ouvre la connexion dans un module à part, `db.js`, qui l'exporte :

```javascript
// db.js
import { DatabaseSync } from "node:sqlite";

export const db = new DatabaseSync("library.db");
```

Les autres modules font `import { db } from "./db.js"`, par exemple `books.js` et `loans.js`.

```scene
lesson: assets/access.scene.json
step: single
```

Node **évalue un module une seule fois**, au premier `import`, puis le garde en cache : les imports suivants reçoivent le même objet. Le module devient un **singleton**, sans classe ni mot-clé. C'est le motif de bien des projets Node : un fichier `db.js` ou `datasource.js` qui ouvre la connexion au démarrage.

## Un pool de connexions, pour un serveur de base

Une seule connexion convient à SQLite, qui lit un fichier dans le même processus. Face à un **serveur** de base, une application web reçoit des requêtes en même temps, et une connexion ne traite qu'une requête SQL à la fois. On utilise alors un **pool** : des connexions gardées ouvertes et réutilisées. Le pool de `pg`, le driver PostgreSQL, part de zéro. Il ouvre une connexion à la demande, jusqu'à une limite, puis la garde après usage pour la prêter à la requête suivante.

```scene
lesson: assets/access.scene.json
step: pool
```

Le pool borne le nombre de connexions (le serveur en accepte un nombre limité) et évite de payer l'ouverture à chaque requête. Les drivers de serveur le proposent : `new Pool()` de `pg`, `createPool()` de `mysql2`. Le pool, lui aussi, se crée **une fois**, dans un module comme `db.js`.

## Le repository : le SQL d'une table à un seul endroit

La connexion est rangée ; reste le SQL. S'il s'écrit partout où l'on a besoin d'un livre, la même table se lit de dix façons. Le **repository**\* regroupe les opérations sur une sorte de données dans un objet :

```javascript
export const bookRepository = {
  findAll() { /* SELECT … */ },
  findById(id) { /* SELECT … WHERE id = ? */ },
  create(book) { /* INSERT … */ },
};
```

Sans repository, la route et l'import écrivent chacun leur SQL ; avec lui, ils appellent des opérations nommées.

```scene
lesson: assets/access.scene.json
step: repository
```

Le reste du code appelle par exemple `bookRepository.findById(2)`. Changer une requête ne touche plus que le repository, et c'est aussi le seul endroit à relire pour la sécurité des requêtes.

> 💡 **\* Le repository n'est pas le seul modèle.** D'autres façons de ranger l'accès aux données existent : le **DAO** (*Data Access Object*), proche du repository ; l'**Active Record**, où l'objet sait s'enregistrer lui-même (`book.save()`) ; le **Data Mapper**, qu'utilisent certains ORM. Leur but est le même : une **couche d'accès aux données** structurée, pour que le SQL ne se disperse pas dans tout le code.

## Le service : une action du métier, plusieurs repositories

Le repository range le SQL d'une table. Entre la route et lui, on ajoute souvent une autre couche : le **service**, qui porte une action du métier. Prêter un livre, par exemple, demande de vérifier le livre, puis d'enregistrer le prêt : deux tables, deux repositories, une seule action.

```scene
lesson: assets/access.scene.json
step: service
```

La route reçoit la requête et répond ; le service applique les **règles du métier** (on ne prête pas un livre qui n'existe pas) ; les repositories parlent à la base. Un même repository sert plusieurs appelants : ici la route `GET /books` et le service. Selon les projets, on rencontre d'autres couches intermédiaires (contrôleurs, cas d'usage…). Dans une petite application, la route peut très bien appeler le repository directement.

## Query builder et ORM : un étage de plus

Le repository écrit encore son SQL à la main. Deux sortes d'outils l'écrivent pour lui : le **query builder** et l'**ORM**. Le tableau les place au-dessus du driver :

| Outil | Ce que vous écrivez | Ce qu'il cache | Exemples |
|---|---|---|---|
| **driver** | le SQL, en texte | le dialogue avec la base | `node:sqlite`, `better-sqlite3`, `pg` |
| **query builder** | des appels de fonctions : `knex("books").where({ id: 2 })` | le texte SQL et ses différences d'une base à l'autre | Knex |
| **ORM** (*Object-Relational Mapping*) | des objets et leurs relations : `books.findOneBy({ id: 2 })` | les tables, les jointures, souvent les migrations | TypeORM, Prisma, Sequelize |

On peut s'arrêter au query builder, sans ORM. Un ORM, lui, a souvent **son propre query builder** dessous (avec TypeORM, `createQueryBuilder()`), qu'on peut appeler quand une requête sort de l'ordinaire. Voici le même `findById(2)` par ces deux chemins, jusqu'à la base.

```scene
lesson: assets/layers-2d.scene.json
step: layers
```

Chaque étage enlève du code à écrire, et **éloigne la requête** de vos yeux : un ORM peut lancer dix requêtes là où vous en attendiez une. Le bit [Query builder et ORM](https://byte-layers.com/fr/bits/query-builder-orm) montre ce qu'on gagne et ce qu'on perd.

> 📖 [Les modules ES sont mis en cache par leur URL (Node.js)](https://nodejs.org/docs/latest-v24.x/api/esm.html#urls) · [La classe `DatabaseSync` de `node:sqlite`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#class-databasesync) · [Le pool de `pg`](https://node-postgres.com/features/pooling)

## Quatre questions pour vérifier ce que vous avez retenu

```quiz
title: "Organiser l'accès aux données"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Deux modules, `books.js` et `loans.js`, font tous les deux `import { db } from \"./db.js\"`. Combien de connexions `db.js` ouvre-t-il ?"
    answers:
      - "Deux : une par module qui l'importe"
      - "Aucune tant qu'on n'a pas appelé une fonction de db.js"
      - "Une : Node évalue db.js au premier import, puis rend le même module"
    correct: 3
    explanation: "Un module ES n'est évalué qu'une fois ; ensuite Node le garde en cache. Le code de premier niveau de db.js, celui qui ouvre la connexion, ne s'exécute donc qu'une fois."
  - prompt: "Pourquoi un serveur web relié à PostgreSQL utilise-t-il un pool plutôt qu'une seule connexion ?"
    answers:
      - "Parce qu'une connexion ne traite qu'une requête SQL à la fois, alors que les visiteurs arrivent en même temps"
      - "Parce que PostgreSQL refuse qu'une connexion reste ouverte"
      - "Parce qu'un pool chiffre les requêtes"
    correct: 1
    explanation: "Le pool garde les connexions ouvertes après usage et les réutilise : plusieurs requêtes avancent en parallèle, sans payer l'ouverture à chaque fois, et sans dépasser la limite du serveur."
  - prompt: "Qu'apporte un repository `bookRepository` ?"
    answers:
      - "Il rend les requêtes plus rapides"
      - "Il range le SQL des livres à un seul endroit, derrière des opérations nommées comme findById"
      - "Il remplace la base de données"
    correct: 2
    explanation: "Le reste du code appelle des opérations du métier ; le SQL ne s'écrit et ne se relit qu'à un endroit."
  - prompt: "Du driver à l'ORM, qu'est-ce qui diminue à chaque étage ?"
    answers:
      - "Le nombre de requêtes envoyées à la base"
      - "La sécurité des requêtes"
      - "Le SQL que vous écrivez, et ce que vous voyez de la requête réellement envoyée"
    correct: 3
    explanation: "Chaque étage écrit une part du SQL à votre place : moins de code, mais une requête que vous ne lisez plus, sauf à activer le journal des requêtes."
```

## Récap

- Ouvrir une connexion dans **chaque fonction** répète du code et paie l'ouverture à chaque appel.
- Un module `db.js` qui ouvre la connexion est **évalué une fois** : tous les modules qui l'importent partagent la même connexion, un **singleton** sans le dire.
- Face à un serveur de base, un **pool** prête des connexions gardées ouvertes et réutilisées, et en borne le nombre.
- Un **repository** range le SQL d'une sorte de données derrière des opérations nommées.
- Un **service** porte une action du métier qui touche plusieurs repositories ; un même repository peut servir plusieurs appelants.
- Le **query builder** écrit le texte SQL et s'utilise seul ; l'**ORM** fait correspondre objets et tables, souvent avec **son propre query builder** dessous. Chaque étage cache un peu plus la requête.

Pour l'écrire vous-même, d'une connexion par fonction jusqu'au repository : [Livres et emprunts avec node:sqlite](https://byte-layers.com/fr/labs/node-sqlite-lab).

```ack
J'ai compris
```
