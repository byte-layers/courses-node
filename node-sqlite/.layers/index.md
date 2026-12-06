---
title: "SQLite dans Node : une base sans serveur avec node:sqlite"
description: "SQLite range toute une base dans un fichier, sans serveur à installer, et Node l'embarque depuis la version 22 : le module node:sqlite. Ouvrir une base avec DatabaseSync, lancer du SQL avec exec, préparer une requête et la lancer avec run, get et all, une base :memory: pour les tests (l'équivalent d'H2 en Java), et le fichier .db qu'on ne versionne pas."
tags:
  - bit
  - nodejs
  - database
  - sqlite
difficulty: intermediate
duration: 15
requires: "0.10.0"
contract:
  goal: "Utiliser une base SQLite intégrée à Node, en fichier ou en mémoire, sans serveur à installer."
  level: intermediate
  profile: [learner, professional]
  knows: ["écrire et lancer un script Node.js", "import / export des modules ES", "lire une requête SQL simple"]
  subject: ["SQLite", "node:sqlite", "DatabaseSync", "exec", "requête préparée : prepare, run, get, all", "base :memory:", ".gitignore d'un fichier de base"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

**SQLite** est une base de données SQL qui tient dans un fichier : pas de serveur à installer, à lancer ni à administrer. Node l'embarque dans le module **`node:sqlite`**. Vous saurez ouvrir une base, créer une table, préparer et lancer des requêtes, utiliser une base en mémoire pour les tests, et pourquoi le fichier de base ne va pas dans Git.

**Prérequis** : [Les modules : import et export](https://byte-layers.com/fr/bits/node-modules), et lire une requête SQL simple (`CREATE TABLE`, `INSERT`, `SELECT`).

# SQLite dans Node

Les exemples gardent la même table de livres, avec un titre et un auteur. Tout tourne avec Node.js 24 seul : aucun paquet npm.

## SQLite : la base est un fichier, pas un serveur

PostgreSQL et MySQL sont des **serveurs** : un programme à part, qui écoute sur le réseau, et à qui votre code envoie ses requêtes. SQLite est une **bibliothèque** : son code tourne dans votre processus et lit un fichier, par exemple `library.db`.

```scene
lesson: assets/sqlite-2d.scene.json
step: file
```

C'est la base des applications mobiles, des navigateurs, de nombreux outils en ligne de commande, et un très bon choix pour apprendre ou pour une petite application. Ses limites : un seul écrivain à la fois, et la base vit sur la machine du fichier. Une application web à plusieurs serveurs prend plutôt un serveur de base.

> ⚠️ **L'avertissement « experimental ».** `node:sqlite` est arrivé dans Node 22.5. Sous Node 22 et les premières versions de Node 24 (constaté sur 24.9), chaque lancement affiche `ExperimentalWarning: SQLite is an experimental feature and might change at any time`. Sur Node 24.18, l'avertissement a disparu : la documentation classe le module en *Release candidate* (stabilité 1.2), ce qui veut dire que son API peut encore changer un peu.

## Ouvrir la base, puis exécuter du SQL avec `exec`

Deux gestes suffisent pour créer une table : `new DatabaseSync(chemin)` **ouvre** la base, et crée le fichier s'il n'existe pas ; `db.exec(sql)` lance du SQL tel quel.

```scene
lesson: assets/sqlite.scene.json
step: exec
```

`exec` accepte plusieurs instructions séparées par des `;` et ne rend rien : c'est l'outil du **schéma** (créer des tables, lancer un fichier `schema.sql`). Le *Sync* de `DatabaseSync` dit que chaque appel **bloque** le programme jusqu'à la réponse : sur un fichier local, une lecture prend quelques microsecondes, une écriture un peu plus, et le code reste simple, sans `await`.

## Préparer une requête, puis la lancer : `run`, `get`, `all`

Pour des valeurs qui changent, on **prépare** la requête. `db.prepare(sql)` rend une **requête préparée** (un `StatementSync`), avec des `?` à la place des valeurs. On la lance ensuite autant de fois qu'on veut, avec des valeurs différentes.

```scene
lesson: assets/sqlite.scene.json
step: prepare
```

Trois méthodes la lancent, selon ce qu'on attend en retour :

| Méthode | Pour | Ce qu'elle rend |
|---|---|---|
| `run(...valeurs)` | `INSERT`, `UPDATE`, `DELETE` | `{ changes, lastInsertRowid }` : lignes touchées, dernier id créé |
| `get(...valeurs)` | lire une ligne | un objet, ou `undefined` si aucune ligne |
| `all(...valeurs)` | lire plusieurs lignes | un tableau d'objets, vide si aucune ligne |

Les objets rendus s'affichent `[Object: null prototype] { id: 1, title: 'Dune', … }` dans la console : des objets sans prototype, qui se lisent comme les autres (`livre.title`).

Les **clés étrangères** sont vérifiées par défaut. Prenez une table d'emprunts, `loans`, dont la colonne `book_id` déclare `REFERENCES books (id)`, et une base de trois livres. Lancé avec `run(42, "Ada")`, `INSERT INTO loans (book_id, borrower) VALUES (?, ?)` est refusé, car le livre 42 n'existe pas : `run` lève `FOREIGN KEY constraint failed`.

Les `?` ne sont pas qu'une commodité : ils protègent de l'injection SQL, le sujet de [Requêtes paramétrées et injection SQL](https://byte-layers.com/fr/bits/sql-parameters).

## `:memory:` : une base qui disparaît avec le processus

À la place d'un nom de fichier, le nom spécial **`":memory:"`** crée une base **en mémoire** :

```javascript
const db = new DatabaseSync(":memory:");
```

Chaque lancement part d'une base vide, et rien ne reste sur le disque.

```scene
lesson: assets/sqlite-2d.scene.json
step: memory
```

C'est l'usage qu'on fait d'**H2** en Java : des tests qui créent leurs tables et leurs données, vérifient, puis disparaissent. Attention au revers, si la production tourne sur PostgreSQL : les tests, eux, parlent le SQL de SQLite, plus permissif. SQLite accepte par exemple le texte `'mille neuf cent'` dans une colonne `year INTEGER` ; PostgreSQL le refuse. Une requête qui passe les tests peut donc échouer en production.

## Le fichier `.db` reste hors du dépôt

On versionne le **code** et le **schéma** (un `schema.sql`, ou des migrations), qui suffisent à recréer la base. Le fichier de base, lui, reste en dehors de Git.

```scene
lesson: assets/sqlite-2d.scene.json
step: git
```

Ce fichier change à chaque écriture, ses différences ne se lisent pas (c'est un fichier binaire), et il peut contenir des données personnelles. Une ligne suffit dans `.gitignore` :

```text
*.db
```

> 📖 [Le module `node:sqlite`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html) · [`new DatabaseSync(path)`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#new-databasesyncpath-options) · [`database.exec(sql)`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#databaseexecsql) · [`database.prepare(sql)`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#databasepreparesql-options) · [La classe `StatementSync`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#class-statementsync)

## Quatre questions pour vérifier ce que vous avez retenu

```quiz
title: "SQLite dans Node"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Que faut-il installer pour utiliser SQLite depuis un script Node.js 24 ?"
    answers:
      - "Rien : le module node:sqlite est livré avec Node"
      - "Un serveur SQLite, lancé à côté du script"
      - "Le paquet npm sqlite3 obligatoirement"
    correct: 1
    explanation: "SQLite est une bibliothèque, pas un serveur, et Node l'embarque dans node:sqlite. Les paquets npm sqlite3 et better-sqlite3 existent aussi, mais ne sont pas nécessaires."
  - prompt: "Vous voulez lire un seul livre par son id. Quelle méthode de la requête préparée prenez-vous ?"
    answers:
      - "run(id)"
      - "exec(id)"
      - "get(id)"
    correct: 3
    explanation: "get rend la première ligne en objet, ou undefined. run sert aux INSERT, UPDATE et DELETE ; exec est une méthode de la base, pas de la requête préparée, et ne rend rien."
  - prompt: "Un test crée sa base avec `new DatabaseSync(\":memory:\")`. Que devient-elle à la fin du test ?"
    answers:
      - "Elle est écrite dans un fichier memory.db"
      - "Elle disparaît avec le processus : le test suivant repart d'une base vide"
      - "Elle reste en mémoire pour le lancement suivant"
    correct: 2
    explanation: "Une base :memory: vit dans le processus ; quand il se termine, elle disparaît. Chaque lancement part d'une base propre."
  - prompt: "Pourquoi ne versionne-t-on pas library.db dans Git ?"
    answers:
      - "Parce qu'il change à chaque écriture, ne se compare pas et peut contenir des données personnelles ; le schéma suffit à le recréer"
      - "Parce que Git refuse les fichiers de plus de 1 Mo"
      - "Parce que SQLite le supprime à chaque lancement"
    correct: 1
    explanation: "On versionne de quoi recréer la base (le schéma, les migrations), pas ses données. Une ligne *.db dans .gitignore suffit."
```

## Récap

- **SQLite** est une base SQL dans un fichier, sans serveur ; Node l'embarque dans **`node:sqlite`**.
- **`new DatabaseSync(chemin)`** ouvre (ou crée) la base ; **`exec`** lance du SQL sans résultat, pour le schéma.
- **`prepare`** rend une requête préparée avec des `?` ; **`run`** écrit, **`get`** lit une ligne, **`all`** lit toutes les lignes.
- **`":memory:"`** donne une base en mémoire, neuve à chaque lancement : l'équivalent d'H2 pour les tests.
- Le fichier **`.db`** reste hors de Git (`*.db` dans `.gitignore`) : on versionne le schéma.

Pour l'écrire vous-même, avec des livres et des emprunts : [Livres et emprunts avec node:sqlite](https://byte-layers.com/fr/labs/node-sqlite-lab).

```ack
J'ai compris
```
