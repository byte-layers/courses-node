---
title: "Requêtes paramétrées et injection SQL"
description: "Coller une saisie dans le texte d'une requête SQL casse la requête au premier titre avec une apostrophe, et ouvre la porte à l'injection SQL : lire une autre table, ou en effacer une. Les requêtes paramétrées envoient le SQL et les valeurs à part ; pour ce qu'un paramètre ne peut pas remplacer, comme un nom de colonne, une liste permise."
tags:
  - bit
  - nodejs
  - database
  - security
difficulty: intermediate
duration: 15
requires: "0.10.0"
contract:
  goal: "Écrire des requêtes paramétrées et comprendre l'injection SQL qu'elles empêchent."
  level: intermediate
  profile: [learner, professional]
  knows: ["écrire et lancer un script Node.js", "les gabarits de chaînes JavaScript (`${…}`)", "lire une requête SQL simple"]
  subject: ["concaténation de SQL", "injection SQL", "requête paramétrée", "paramètre positionnel ? et nommé :nom", "liste permise"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Une requête SQL construite en collant une saisie dans son texte change de forme selon ce que tape l'utilisateur. Au mieux elle casse, au pire elle exécute ce qu'un attaquant a écrit : c'est l'**injection SQL**, l'une des failles les plus anciennes et toujours l'une des plus exploitées. Vous verrez comment elle marche, et comment les **requêtes paramétrées** l'empêchent.

**Prérequis** : [SQLite dans Node](https://byte-layers.com/fr/bits/node-sqlite), pour `prepare`, `run` et `all`, et les gabarits de chaînes JavaScript (`` `Bonjour ${nom}` ``).

# Requêtes paramétrées et injection SQL

Les exemples tournent avec `node:sqlite`, sur une table `books` et une table `loans` qui note qui a emprunté quoi. La recherche d'un livre par son titre est le cas d'école : un champ de texte, et une requête qui en dépend.

## La saisie collée dans le texte de la requête

Le premier réflexe est de construire le SQL avec un gabarit :

```javascript
const text = process.argv[2];
const sql = `SELECT id, title, author FROM books WHERE title LIKE '%${text}%'`;
const books = db.prepare(sql).all();
```

Le visiteur cherche `dune` : le programme colle ce mot dans le texte de la requête, puis l'envoie.

```scene
lesson: assets/injection.scene.json
step: concat
```

La base ne voit pas « le code » d'un côté et « la saisie » de l'autre : elle reçoit **un seul texte SQL**, assemblé par votre programme. Tout ce que tape le visiteur en fait partie.

## Une apostrophe, et la requête ne se lit plus

Un titre comme `L'Étranger`, cherché ou ajouté, fait échouer la requête.

```scene
lesson: assets/injection.scene.json
step: quote
```

Lancée pour de vrai avec `node:sqlite`, la requête s'arrête sur cette erreur :

```text
Error: near "Étranger": syntax error
  code: 'ERR_SQLITE_ERROR'
```

L'apostrophe a fermé la chaîne SQL ouverte par le code. On pourrait doubler les apostrophes à la main (`L''Étranger`), mais ce n'est que le symptôme : la saisie **change la forme** de la requête.

## L'injection SQL : la saisie devient du code

Un attaquant tape une saisie écrite exprès pour profiter de cette forme qui change : `' UNION SELECT id, borrower, loaned_at FROM loans --`.

```scene
lesson: assets/injection.scene.json
step: inject
```

Cette saisie tient en trois morceaux :

| Morceau de la saisie | Effet dans la requête |
|---|---|
| `'` | ferme la chaîne du `LIKE` |
| `UNION SELECT id, borrower, loaned_at FROM loans` | ajoute une seconde requête, sur une autre table, avec trois colonnes comme la première |
| `--` | met en commentaire la fin de la requête du code (le `%'`) |

La recherche de livres affiche alors les noms des emprunteurs. Avec `db.exec`, qui accepte **plusieurs instructions**, une saisie comme `'); DROP TABLE loans; --` dans un ajout de livre efface la table. `prepare` ne compile que la **première** instruction et ignore la suite : il bloque le `DROP`, mais pas l'`UNION`.

## Une requête paramétrée : le SQL et les valeurs voyagent à part

Le remède ne consiste pas à nettoyer la saisie, mais à ne jamais la mettre dans le texte SQL. On écrit un **paramètre**, `?`, à la place de la valeur, et on donne la valeur au lancement :

```javascript
const search = db.prepare(
  "SELECT id, title, author FROM books WHERE title LIKE '%' || ? || '%'",
);
const books = search.all(text);
```

La saisie de l'attaquant arrive alors à part, comme une simple valeur.

```scene
lesson: assets/injection.scene.json
step: params
```

La base compile la requête **avant** de connaître la valeur : sa forme est fixée, quoi que la valeur contienne. `||` est la concaténation de SQL : les `%` du `LIKE` s'ajoutent dans la base, pas dans votre JavaScript. `node:sqlite` accepte aussi des **paramètres nommés**, plus lisibles quand il y en a plusieurs :

```javascript
db.prepare("INSERT INTO books (title, author) VALUES (:title, :author)")
  .run({ title: "L'Étranger", author: "Albert Camus" });
```

> 💡 **Remarque.** Le même principe porte d'autres écritures. `db.createTagStore()` de `node:sqlite`, comme le paquet `postgres` pour PostgreSQL, propose un gabarit étiqueté, `` sql`SELECT * FROM books WHERE title = ${text}` ``, qui envoie `${text}` en paramètre au lieu de le coller. Knex et les ORM paramètrent aussi leurs requêtes : c'est le SQL brut qu'on leur passe (`knex.raw`, `query`) qui redemande de la vigilance.

## Un nom de colonne ne se paramètre pas : une liste permise

Un `?` remplace une **valeur**, jamais un nom de table, de colonne ou un mot SQL : `ORDER BY ?` trie par une constante, sans erreur, et sans trier. Quand le visiteur choisit le tri, on vérifie son choix dans une **liste permise** avant de l'écrire dans le SQL :

```javascript
const SORTABLE = ["title", "author"];
const column = SORTABLE.includes(sort) ? sort : "title";
const books = db.prepare(`SELECT * FROM books ORDER BY ${column}`).all();
```

Un choix permis arrive jusqu'à la base ; un choix piégé ne l'atteint jamais.

```scene
lesson: assets/injection.scene.json
step: limits
```

La valeur collée ici ne vient plus de la saisie : c'est l'un des deux noms écrits dans le code.

> 📖 [Les paramètres d'une requête préparée (`node:sqlite`)](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#binding-parameters) · [Se protéger de l'injection SQL (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)

## Quatre questions pour vérifier ce que vous avez retenu

```quiz
title: "Requêtes paramétrées et injection SQL"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Une recherche construit `WHERE title LIKE '%${text}%'`. Le visiteur tape `L'Étranger`. Que se passe-t-il ?"
    answers:
      - "La recherche trouve le livre"
      - "SQLite double l'apostrophe tout seul"
      - "La requête échoue : l'apostrophe ferme la chaîne SQL et la suite ne se lit plus"
    correct: 3
    explanation: "La saisie fait partie du texte SQL : son apostrophe ferme la chaîne ouverte par le code, et la base signale une erreur de syntaxe."
  - prompt: "Pourquoi une requête paramétrée empêche-t-elle l'injection ?"
    answers:
      - "Parce qu'elle supprime les apostrophes de la saisie"
      - "Parce que la base compile le SQL avant de recevoir la valeur, qui reste une valeur quoi qu'elle contienne"
      - "Parce qu'elle chiffre la requête"
    correct: 2
    explanation: "Le texte SQL et les valeurs voyagent à part : la forme de la requête est fixée avant que la saisie n'arrive, rien n'est nettoyé ni supprimé."
  - prompt: "Avec node:sqlite, quelle saisie peut effacer une table si le code la colle dans le SQL ?"
    answers:
      - "Une saisie avec `; DROP TABLE …` passée à db.exec, qui lance plusieurs instructions"
      - "Une saisie avec `; DROP TABLE …` passée à db.prepare(…).all(), qui lance toutes les instructions"
      - "Aucune : SQLite refuse DROP TABLE"
    correct: 1
    explanation: "exec lance toutes les instructions séparées par des points-virgules. prepare ne compile que la première et ignore le reste, ce qui bloque le DROP mais pas un UNION."
  - prompt: "Le visiteur choisit la colonne de tri. Comment l'écrire sans risque ?"
    answers:
      - "ORDER BY ?, avec la colonne en paramètre"
      - "En retirant les espaces du nom"
      - "En vérifiant le nom dans une liste permise écrite dans le code, avant de l'écrire dans le SQL"
    correct: 3
    explanation: "Un paramètre remplace une valeur, pas un nom de colonne : ORDER BY ? trierait par une constante. On écrit dans le SQL un nom choisi dans une liste fixée par le code."
```

## Récap

- Coller une saisie dans le texte SQL fait de la saisie une **partie de la requête** : elle casse au premier titre avec une apostrophe.
- L'**injection SQL** profite de cette forme qui change : `' UNION SELECT …` lit une autre table, et avec `exec`, `'; DROP TABLE …` en efface une.
- Une **requête paramétrée** (`?` ou `:nom`) envoie le SQL et les valeurs **à part** : la valeur ne devient jamais du SQL.
- Un paramètre ne remplace qu'une **valeur** : un nom de colonne choisi par l'utilisateur passe par une **liste permise**.

Pour provoquer l'injection puis la corriger vous-même : [Livres et emprunts avec node:sqlite](https://byte-layers.com/fr/labs/node-sqlite-lab).

```ack
J'ai compris
```
