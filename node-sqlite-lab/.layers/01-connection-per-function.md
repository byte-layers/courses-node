---
title: "01 - Une connexion ouverte dans chaque fonction"
description: "Créer le projet et la base library.db à partir d'un schéma, écrire listBooks, findBook et lendBook qui ouvrent chacune leur connexion avec DatabaseSync, puis mesurer ce que coûtent ces ouvertures répétées."
---

Cette étape pose la base et la première version de l'accès aux données. La première section est un **support** : chaque bloc se lance avec ▶. Les deux suivantes sont des **objectifs**.

## 01.1 - Créer le projet et la base

`node:sqlite` est livré avec Node 22.5 et plus ; ce lab demande Node 24 (`node -v` affiche votre version), et le contrôle de la section 01.2 le vérifie. Il est testé avec Node 24.18.

Créez le dossier du projet, un `package.json`, et passez le projet en **modules ES** :

```exec
mkdir -p ~/byte-layers/node/sqlite-lab && cd ~/byte-layers/node/sqlite-lab && npm init -y && npm pkg set type=module
```

Le schéma de la base tient dans un fichier SQL, `schema.sql` : les deux tables, cinq livres et deux emprunts. Il commence par supprimer les tables : le relancer remet la base à zéro. Le bloc suivant écrit le fichier avec `cat` :


```exec
cat > ~/byte-layers/node/sqlite-lab/schema.sql <<'EOF'
DROP TABLE IF EXISTS loans;
DROP TABLE IF EXISTS books;

CREATE TABLE books (
  id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  author TEXT NOT NULL
);

CREATE TABLE loans (
  id INTEGER PRIMARY KEY,
  book_id INTEGER NOT NULL REFERENCES books (id),
  borrower TEXT NOT NULL,
  loaned_at TEXT NOT NULL
);

INSERT INTO books (title, author) VALUES
  ('Dune', 'Frank Herbert'),
  ('Fondation', 'Isaac Asimov'),
  ('Hypérion', 'Dan Simmons'),
  ('La Main gauche de la nuit', 'Ursula K. Le Guin'),
  ('Neuromancien', 'William Gibson');

INSERT INTO loans (book_id, borrower, loaned_at) VALUES
  (1, 'Ada Lovelace', '2026-11-02'),
  (3, 'Alan Turing', '2026-11-15');
EOF
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cat > …/schema.sql` | écrit ce que `cat` reçoit dans le fichier, créé ou remplacé |
> | `<<'EOF'` … `EOF` | donne à `cat` tout le texte jusqu'à la ligne `EOF` ; les guillemets autour du premier `EOF` empêchent le shell d'interpréter `$` et `` ` `` dans le texte |
>
> Les autres fichiers donnés du lab s'écrivent de la même façon.

Le script `setup-db.js` lit ce fichier et le passe à `db.exec`, qui lance plusieurs instructions d'un coup. `new DatabaseSync(chemin)` crée le fichier `library.db` s'il n'existe pas. `import.meta.dirname` est le dossier du script : la base se crée à côté de lui, d'où que vous lanciez la commande.

```exec
cat > ~/byte-layers/node/sqlite-lab/setup-db.js <<'EOF'
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

const sql = readFileSync(join(import.meta.dirname, "schema.sql"), "utf8");
const db = new DatabaseSync(join(import.meta.dirname, "library.db"));
db.exec(sql);
db.close();
console.log("Base créée : library.db");
EOF
```

Lancez-le depuis le dossier du lab : il crée `library.db` et y joue tout le schéma.

```exec
cd ~/byte-layers/node/sqlite-lab && node setup-db.js
```

Le terminal affiche `Base créée : library.db`, et rien d'autre : sur Node 24.18, `node:sqlite` n'affiche plus l'avertissement `ExperimentalWarning` des versions précédentes.

```acknowledge
La base library.db est créée
```


## 01.2 - Écrire trois fonctions qui ouvrent chacune leur connexion

<!-- goal: implement, run -->

La première version s'écrit sans organisation : un fichier `books.js` avec trois fonctions, et chacune **ouvre** sa connexion, lance sa requête, puis la **ferme**.

| Fonction | Ce qu'elle fait | Ce qu'elle rend |
|---|---|---|
| `listBooks()` | `SELECT id, title, author FROM books ORDER BY title` | le tableau des livres |
| `findBook(id)` | le livre dont l'`id` est donné | le livre, ou `undefined` |
| `lendBook(bookId, borrower)` | `INSERT INTO loans (book_id, borrower, loaned_at) VALUES (?, ?, ?)`, avec la date du jour | l'`id` du nouvel emprunt |

Le programme `app.js`, qui appellera vos trois fonctions, vous est donné. Le bloc suivant l'écrit :

```exec
cat > ~/byte-layers/node/sqlite-lab/app.js <<'EOF'
import { listBooks, findBook, lendBook } from "./books.js";

console.log("Les livres :");
for (const book of listBooks()) console.log(`  ${book.id}. ${book.title}, ${book.author}`);

const book = findBook(2);
console.log(`Le livre 2 : ${book.title}`);

const loanId = lendBook(2, "Grace Hopper");
console.log(`Emprunt n° ${loanId} enregistré pour Grace Hopper`);
EOF
```

🚧 **À écrire** : créez `books.js` à partir de ce squelette, et complétez les trois fonctions. Chacune commence par `new DatabaseSync(DB_PATH)` et finit par `db.close()`, avant de rendre son résultat.

```javascript
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

const DB_PATH = join(import.meta.dirname, "library.db");

export function listBooks() {
  // TODO : ouvrir, préparer le SELECT, .all(), fermer, rendre les livres
}

export function findBook(id) {
  // TODO : la même chose avec WHERE id = ? et .get(id)
}

export function lendBook(bookId, borrower) {
  const today = new Date().toISOString().slice(0, 10); // "2026-11-30"
  // TODO : l'INSERT avec .run(bookId, borrower, today), rendre lastInsertRowid
}
```

📖 [`new DatabaseSync(path)`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#new-databasesyncpath-options) · [`database.prepare(sql)`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#databasepreparesql-options) · [`statement.all()`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#statementallnamedparameters-anonymousparameters), [`get()`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#statementgetnamedparameters-anonymousparameters), [`run()`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#statementrunnamedparameters-anonymousparameters) · [`database.close()`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#databaseclose)

```hint
Rangez le résultat dans une variable **avant** de fermer : `const books = db.prepare("…").all(); db.close(); return books;`. Pour `lendBook`, `run` rend un objet `{ changes, lastInsertRowid }` : c'est `lastInsertRowid` qu'on rend.
```

Le contrôle suivant vérifie votre version de Node, importe `books.js` et appelle les trois fonctions ; dans une copie, il remplace la base entre deux appels pour voir si chaque appel rouvre le fichier ; puis il lance `app.js` :

```verify
node -e 'process.exit(Number(process.versions.node.split(".")[0]) >= 24 ? 0 : 1)' || { echo "Node $(node -v) est trop ancien : installez Node 24 (LTS) depuis nodejs.org ou avec nvm (nvm install 24)."; exit 1; }
D=~/byte-layers/node/sqlite-lab
[ -f "$D/library.db" ] || { echo "Il n'y a pas de library.db dans $D : lancez node setup-db.js (section 01.1)."; exit 1; }
[ -f "$D/books.js" ] || { echo "Il n'y a pas de books.js dans $D."; exit 1; }
cd "$D" && node --input-type=module <<'JS' || exit 1
const m = await import("./books.js");
for (const f of ["listBooks", "findBook", "lendBook"]) {
  if (typeof m[f] !== "function") { console.log(`books.js n'exporte pas la fonction ${f}.`); process.exit(1); }
}
const books = m.listBooks();
if (!Array.isArray(books) || books.length < 5) { console.log("listBooks() ne rend pas le tableau des livres."); process.exit(1); }
if (books[0].title !== "Dune") { console.log(`listBooks() commence par ${books[0].title} : triez par titre (ORDER BY title).`); process.exit(1); }
if (m.findBook(2)?.title !== "Fondation") { console.log("findBook(2) ne rend pas le livre Fondation."); process.exit(1); }
if (m.findBook(999) !== undefined) { console.log("findBook(999) devrait rendre undefined : aucun livre n'a cet id."); process.exit(1); }
const id = m.lendBook(1, "Test du lab");
if (typeof id !== "number" && typeof id !== "bigint") { console.log("lendBook() doit rendre l'id du nouvel emprunt (lastInsertRowid)."); process.exit(1); }
JS
# Chaque appel ouvre-t-il sa connexion ? Dans une copie, on remplace library.db entre deux appels :
# une fonction qui ouvre la base à chaque appel lit le nouveau fichier, une connexion gardée lit l'ancien.
T=$(mktemp -d) && cp "$D/books.js" "$D/package.json" "$D/library.db" "$T/" && cd "$T" || exit 1
node --input-type=module <<'JS' || exit 1
import { renameSync } from "node:fs";
import { DatabaseSync } from "node:sqlite";
const m = await import("./books.js");
m.findBook(2); m.listBooks();
renameSync("library.db", "old.db");
const fresh = new DatabaseSync("library.db");
fresh.exec("CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT NOT NULL, author TEXT NOT NULL); CREATE TABLE loans (id INTEGER PRIMARY KEY, book_id INTEGER NOT NULL REFERENCES books (id), borrower TEXT NOT NULL, loaned_at TEXT NOT NULL); INSERT INTO books (id, title, author) VALUES (2, 'Nouveau fichier', 'Contrôle');");
const fail = (f) => { console.log(`${f} ne rouvre pas la base à chaque appel : dans cette version, chaque fonction ouvre sa connexion, puis la ferme.`); process.exit(1); };
if (m.findBook(2)?.title !== "Nouveau fichier") fail("findBook");
if (m.listBooks()[0]?.title !== "Nouveau fichier") fail("listBooks");
m.lendBook(2, "Contrôle");
if (fresh.prepare("SELECT count(*) AS n FROM loans").get().n !== 1) fail("lendBook");
JS
rm -rf "$T"
node "$D/app.js" | grep -q "Le livre 2 : Fondation" || { echo "node app.js n'affiche pas « Le livre 2 : Fondation »."; exit 1; }
echo "Les trois fonctions marchent, et chacune ouvre sa connexion."
```

````solution
`books.js` :

```javascript
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

const DB_PATH = join(import.meta.dirname, "library.db");

export function listBooks() {
  const db = new DatabaseSync(DB_PATH);
  const books = db.prepare("SELECT id, title, author FROM books ORDER BY title").all();
  db.close();
  return books;
}

export function findBook(id) {
  const db = new DatabaseSync(DB_PATH);
  const book = db.prepare("SELECT id, title, author FROM books WHERE id = ?").get(id);
  db.close();
  return book;
}

export function lendBook(bookId, borrower) {
  const db = new DatabaseSync(DB_PATH);
  const today = new Date().toISOString().slice(0, 10);
  const result = db
    .prepare("INSERT INTO loans (book_id, borrower, loaned_at) VALUES (?, ?, ?)")
    .run(bookId, borrower, today);
  db.close();
  return result.lastInsertRowid;
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/node/sqlite-lab/books.js <<'EOF'
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

const DB_PATH = join(import.meta.dirname, "library.db");

export function listBooks() {
  const db = new DatabaseSync(DB_PATH);
  const books = db.prepare("SELECT id, title, author FROM books ORDER BY title").all();
  db.close();
  return books;
}

export function findBook(id) {
  const db = new DatabaseSync(DB_PATH);
  const book = db.prepare("SELECT id, title, author FROM books WHERE id = ?").get(id);
  db.close();
  return book;
}

export function lendBook(bookId, borrower) {
  const db = new DatabaseSync(DB_PATH);
  const today = new Date().toISOString().slice(0, 10);
  const result = db
    .prepare("INSERT INTO loans (book_id, borrower, loaned_at) VALUES (?, ?, ?)")
    .run(bookId, borrower, today);
  db.close();
  return result.lastInsertRowid;
}
EOF
```
````

Lancez-le : il appelle vos trois fonctions, donc ouvre trois connexions.

```exec
cd ~/byte-layers/node/sqlite-lab && node app.js
```

Le terminal liste les cinq livres par ordre de titre, puis `Le livre 2 : Fondation` et `Emprunt n° … enregistré pour Grace Hopper` : le numéro dépend des emprunts déjà enregistrés, le contrôle en a ajouté quelques-uns.


## 01.3 - Mesurer ce que coûtent les ouvertures

<!-- goal: observe -->

Le code marche. 🧪 **Expérience** : combien coûte d'ouvrir et de fermer la base à chaque appel ? Le programme `bench.js` appelle `findBook` 2 000 fois et chronomètre avec `performance.now()` :

```exec
cat > ~/byte-layers/node/sqlite-lab/bench.js <<'EOF'
import { findBook } from "./books.js";

const N = 2000;
const start = performance.now();
for (let i = 0; i < N; i++) findBook((i % 5) + 1);
const ms = performance.now() - start;
console.log(`${N} lectures : ${ms.toFixed(0)} ms, soit ${((ms * 1000) / N).toFixed(1)} µs par lecture`);
EOF
```

Lancez-le deux ou trois fois, le chiffre varie un peu :

```exec
cd ~/byte-layers/node/sqlite-lab && node bench.js
```

Sur un Mac récent, la mesure donne de l'ordre de `2000 lectures : 95 ms, soit 47.4 µs par lecture`. Notez votre chiffre : l'étape 02 refait la mesure avec une connexion unique.

Chaque lecture paie l'ouverture du fichier, la lecture de son en-tête, la compilation de la requête, puis la fermeture. Avec SQLite, c'est quelques dizaines de microsecondes ; avec un serveur comme PostgreSQL, ce serait une connexion réseau et une authentification à chaque appel, plusieurs millisecondes. Les trois fonctions répètent aussi les mêmes lignes : une fermeture oubliée laisserait une connexion ouverte.

```acknowledge
J'ai noté ma mesure
```
