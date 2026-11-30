---
title: "02 - Une connexion unique et deux repositories"
description: "Ouvrir la connexion une seule fois dans un module db.js, constater qu'un module ES n'est évalué qu'une fois, écrire le repository des livres avec des requêtes préparées une fois pour toutes, puis celui des emprunts avec une jointure, et refaire la mesure."
---

L'étape 01 a laissé deux défauts : la connexion s'ouvre à chaque appel, et le SQL se répète dans chaque fonction. Cette étape les règle l'un après l'autre : un **module de connexion** unique, puis des **repositories**, un objet par table qui range son SQL. Les trois sections sont des **objectifs**.

## 02.1 - Ouvrir la connexion une fois, et le repository des livres

<!-- goal: implement -->

Un **module ES** n'est évalué qu'**une fois**, au premier `import` ; les imports suivants reçoivent le même objet. Un module `db.js` qui ouvre la connexion et l'exporte devient donc un singleton, sans classe. Il affiche un message à son évaluation, pour qu'on la voie :

```javascript
console.log("db.js : connexion ouverte");
```

Le **repository des livres**, `book-repository.js`, importe `db` et exporte un objet `bookRepository` à trois opérations. Ses requêtes se **préparent une fois**, au chargement du module, et se relancent à chaque appel :

| Opération | Requête préparée | Ce qu'elle rend |
|---|---|---|
| `findAll()` | `SELECT id, title, author FROM books ORDER BY title` | le tableau des livres |
| `findById(id)` | `… WHERE id = ?` | le livre, ou `undefined` |
| `create({ title, author })` | `INSERT INTO books (title, author) VALUES (?, ?)` | le livre créé, relu avec `findById` |

🚧 **À écrire** : créez `db.js`, qui ouvre `library.db` (à côté du fichier, avec `import.meta.dirname`), exporte la connexion sous le nom `db` et affiche le message ci-dessus. Puis créez `book-repository.js` à partir de ce squelette :

```javascript
import { db } from "./db.js";

const selectAll = db.prepare("SELECT id, title, author FROM books ORDER BY title");
// TODO : selectById et insert, préparées ici aussi

export const bookRepository = {
  findAll() {
    return selectAll.all();
  },
  // TODO : findById(id) et create({ title, author })
};
```

📖 [Les modules ES sont mis en cache par leur URL](https://nodejs.org/docs/latest-v24.x/api/esm.html#urls) · [`import.meta.dirname`](https://nodejs.org/docs/latest-v24.x/api/esm.html#importmetadirname) · [La classe `StatementSync`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#class-statementsync) · [`statement.run()`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#statementrunnamedparameters-anonymousparameters)

```hint
`db.js` tient en quatre lignes : deux `import`, `export const db = new DatabaseSync(join(import.meta.dirname, "library.db"));`, puis le `console.log`. Dans `create`, `run` rend `{ lastInsertRowid }` : rendez `this.findById(lastInsertRowid)`.
```

Le contrôle suivant importe votre repository, lit un livre, en crée un, puis vérifie que `book-repository.js` n'ouvre aucune connexion lui-même :

```verify
D=~/byte-layers/node/sqlite-lab
[ -f "$D/db.js" ] || { echo "Il n'y a pas de db.js dans $D."; exit 1; }
[ -f "$D/book-repository.js" ] || { echo "Il n'y a pas de book-repository.js dans $D."; exit 1; }
cd "$D" && node --input-type=module <<'JS' > /dev/null || exit 1
const { bookRepository } = await import("./book-repository.js");
const fail = (m) => { console.error(m); process.exit(1); };
if (!bookRepository) fail("book-repository.js n'exporte pas bookRepository.");
for (const f of ["findAll", "findById", "create"]) {
  if (typeof bookRepository[f] !== "function") fail(`bookRepository n'a pas d'opération ${f}.`);
}
if (bookRepository.findAll().length < 5) fail("findAll() ne rend pas les livres.");
if (bookRepository.findById(2)?.title !== "Fondation") fail("findById(2) ne rend pas Fondation.");
if (bookRepository.findById(999) !== undefined) fail("findById(999) devrait rendre undefined.");
const book = bookRepository.create({ title: "Ubik", author: "Philip K. Dick" });
if (book?.title !== "Ubik" || !book.id) fail("create() doit rendre le livre créé, avec son id.");
JS
grep -q "new DatabaseSync" "$D/book-repository.js" && { echo "book-repository.js ouvre sa propre connexion : importez db depuis ./db.js."; exit 1; }
echo "db.js ouvre la connexion, et bookRepository la partage."
```

````solution
`db.js` :

```javascript
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

export const db = new DatabaseSync(join(import.meta.dirname, "library.db"));
console.log("db.js : connexion ouverte");
```

`book-repository.js` :

```javascript
import { db } from "./db.js";

const selectAll = db.prepare("SELECT id, title, author FROM books ORDER BY title");
const selectById = db.prepare("SELECT id, title, author FROM books WHERE id = ?");
const insert = db.prepare("INSERT INTO books (title, author) VALUES (?, ?)");

export const bookRepository = {
  findAll() {
    return selectAll.all();
  },
  findById(id) {
    return selectById.get(id);
  },
  create({ title, author }) {
    const { lastInsertRowid } = insert.run(title, author);
    return this.findById(lastInsertRowid);
  },
};
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/node/sqlite-lab/db.js <<'EOF'
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

export const db = new DatabaseSync(join(import.meta.dirname, "library.db"));
console.log("db.js : connexion ouverte");
EOF
cat > ~/byte-layers/node/sqlite-lab/book-repository.js <<'EOF'
import { db } from "./db.js";

const selectAll = db.prepare("SELECT id, title, author FROM books ORDER BY title");
const selectById = db.prepare("SELECT id, title, author FROM books WHERE id = ?");
const insert = db.prepare("INSERT INTO books (title, author) VALUES (?, ?)");

export const bookRepository = {
  findAll() {
    return selectAll.all();
  },
  findById(id) {
    return selectById.get(id);
  },
  create({ title, author }) {
    const { lastInsertRowid } = insert.run(title, author);
    return this.findById(lastInsertRowid);
  },
};
EOF
```
````


## 02.2 - Le repository des emprunts, à vous

<!-- goal: implement, run -->

Même schéma, moins guidé. 🚧 **À écrire** : deux fichiers.

D'abord `loan-repository.js`, qui exporte `loanRepository` avec deux opérations :

| Opération | Ce qu'elle fait | Ce qu'elle rend |
|---|---|---|
| `lend(bookId, borrower)` | l'`INSERT` dans `loans`, avec la date du jour, comme `lendBook` à l'étape 01 | l'`id` du nouvel emprunt |
| `listWithTitles()` | les emprunts **avec le titre** de leur livre, par une jointure `JOIN books ON books.id = loans.book_id`, triés par `loans.id` | des objets `{ id, borrower, loanedAt, title }` |

La colonne s'appelle `loaned_at` ; un alias, `loans.loaned_at AS loanedAt`, donne au champ le nom attendu en JavaScript.

Puis remplacez `app.js` : il ne passe plus par `books.js`, mais par les deux repositories. Il affiche la liste des livres, enregistre l'emprunt du livre 2 par Grace Hopper (`Emprunt n° <id> enregistré`), puis la liste des emprunts, une ligne par emprunt sous la forme `  <loanedAt> : <title>, emprunté par <borrower>`.

📖 [`statement.all()`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#statementallnamedparameters-anonymousparameters) · [La jointure `JOIN` (SQLite)](https://www.sqlite.org/lang_select.html#fromclause)

```hint
Préparez les deux requêtes en haut du module, comme dans `book-repository.js`. Dans `app.js`, importez `bookRepository` et `loanRepository`, puis trois boucles ou appels. La jointure : `SELECT loans.id, loans.borrower, loans.loaned_at AS loanedAt, books.title FROM loans JOIN books ON books.id = loans.book_id ORDER BY loans.id`.
```

Le contrôle suivant lance `app.js`, compte les lignes « connexion ouverte » et cherche les emprunts avec leurs titres :

```verify
D=~/byte-layers/node/sqlite-lab
[ -f "$D/loan-repository.js" ] || { echo "Il n'y a pas de loan-repository.js dans $D."; exit 1; }
grep -q "books.js" "$D/app.js" && { echo "app.js importe encore books.js : passez par bookRepository et loanRepository."; exit 1; }
OUT=$(node "$D/app.js") || { echo "node app.js échoue : relisez son message d'erreur."; exit 1; }
N=$(echo "$OUT" | grep -c "db.js : connexion ouverte")
[ "$N" = "1" ] || { echo "Le message de db.js s'affiche $N fois : on l'attend une seule fois. Les repositories importent-ils bien ./db.js ?"; exit 1; }
echo "$OUT" | grep -q "Dune, emprunté par Ada Lovelace" || { echo "La liste des emprunts n'affiche pas « Dune, emprunté par Ada Lovelace » : vérifiez la jointure et l'alias loanedAt."; exit 1; }
echo "$OUT" | grep -q "Fondation, emprunté par Grace Hopper" || { echo "L'emprunt de Grace Hopper n'apparaît pas : vérifiez lend()."; exit 1; }
echo "Une seule connexion pour deux repositories, et la jointure rend les titres."
```

````solution
`loan-repository.js` :

```javascript
import { db } from "./db.js";

const insert = db.prepare("INSERT INTO loans (book_id, borrower, loaned_at) VALUES (?, ?, ?)");
const selectWithTitles = db.prepare(`
  SELECT loans.id, loans.borrower, loans.loaned_at AS loanedAt, books.title
  FROM loans JOIN books ON books.id = loans.book_id
  ORDER BY loans.id`);

export const loanRepository = {
  lend(bookId, borrower) {
    const today = new Date().toISOString().slice(0, 10);
    return insert.run(bookId, borrower, today).lastInsertRowid;
  },
  listWithTitles() {
    return selectWithTitles.all();
  },
};
```

`app.js` :

```javascript
import { bookRepository } from "./book-repository.js";
import { loanRepository } from "./loan-repository.js";

console.log("Les livres :");
for (const book of bookRepository.findAll()) console.log(`  ${book.id}. ${book.title}, ${book.author}`);

const loanId = loanRepository.lend(2, "Grace Hopper");
console.log(`Emprunt n° ${loanId} enregistré`);

console.log("Les emprunts :");
for (const loan of loanRepository.listWithTitles()) {
  console.log(`  ${loan.loanedAt} : ${loan.title}, emprunté par ${loan.borrower}`);
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/node/sqlite-lab/loan-repository.js <<'EOF'
import { db } from "./db.js";

const insert = db.prepare("INSERT INTO loans (book_id, borrower, loaned_at) VALUES (?, ?, ?)");
const selectWithTitles = db.prepare(`
  SELECT loans.id, loans.borrower, loans.loaned_at AS loanedAt, books.title
  FROM loans JOIN books ON books.id = loans.book_id
  ORDER BY loans.id`);

export const loanRepository = {
  lend(bookId, borrower) {
    const today = new Date().toISOString().slice(0, 10);
    return insert.run(bookId, borrower, today).lastInsertRowid;
  },
  listWithTitles() {
    return selectWithTitles.all();
  },
};
EOF
cat > ~/byte-layers/node/sqlite-lab/app.js <<'EOF'
import { bookRepository } from "./book-repository.js";
import { loanRepository } from "./loan-repository.js";

console.log("Les livres :");
for (const book of bookRepository.findAll()) console.log(`  ${book.id}. ${book.title}, ${book.author}`);

const loanId = loanRepository.lend(2, "Grace Hopper");
console.log(`Emprunt n° ${loanId} enregistré`);

console.log("Les emprunts :");
for (const loan of loanRepository.listWithTitles()) {
  console.log(`  ${loan.loanedAt} : ${loan.title}, emprunté par ${loan.borrower}`);
}
EOF
```
````

Lancez-le, et comptez les lignes `db.js : connexion ouverte` :

```exec
cd ~/byte-layers/node/sqlite-lab && node app.js
```

`app.js` importe deux repositories, qui importent tous les deux `db.js` : le message ne s'affiche **qu'une fois**, en tête. Suivent les livres, puis les emprunts, par exemple `2026-11-02 : Dune, emprunté par Ada Lovelace`.


## 02.3 - Refaire la mesure

<!-- goal: observe -->

🧪 **Expérience** : la même mesure qu'à l'étape 01, mais à travers le repository, sur la connexion unique et une requête préparée une fois. Remplacez `bench.js` :

```exec
cat > ~/byte-layers/node/sqlite-lab/bench.js <<'EOF'
import { bookRepository } from "./book-repository.js";

const N = 2000;
const start = performance.now();
for (let i = 0; i < N; i++) bookRepository.findById((i % 5) + 1);
const ms = performance.now() - start;
console.log(`${N} lectures : ${ms.toFixed(0)} ms, soit ${((ms * 1000) / N).toFixed(1)} µs par lecture`);
EOF
```

Lancez-le, et comparez au chiffre de l'étape 01 :

```exec
cd ~/byte-layers/node/sqlite-lab && node bench.js
```

Sur le même Mac, `2000 lectures : 7 ms, soit 3.6 µs par lecture` : plus de dix fois moins par lecture. La différence, c'est l'ouverture du fichier et la compilation de la requête, payées une fois au lieu de 2 000.

```acknowledge
J'ai comparé les deux mesures
```

> ⚖️ **Remarque.** Avec SQLite, une connexion unique suffit : la base est un fichier lu dans le même processus. Face à un **serveur** de base, une application web garde la même organisation, mais `db.js` crée un **pool** de connexions (`new Pool()` de `pg`), parce qu'une connexion ne traite qu'une requête à la fois.