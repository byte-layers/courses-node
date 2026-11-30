---
title: "03 - Le repository avec TypeORM"
description: "Installer TypeORM, décrire les entités Book et Loan avec EntitySchema en JavaScript, écrire la DataSource, générer la migration à partir des entités et l'appliquer, réécrire le repository avec les repositories de TypeORM, puis compter les requêtes d'un N+1 dans le journal."
---

TypeORM est un **ORM** : vous décrivez des **entités** et leurs **relations**, il en déduit les tables, écrit les requêtes et **génère** les migrations. Les cinq sections sont des **objectifs** ; la quatrième, le repository, est moins guidée.

## 03.1 - Installer TypeORM, et décrire les entités

<!-- goal: install, configure -->

TypeORM s'installe seul : il réutilise le `better-sqlite3@12` de l'étape 02.

```exec
cd ~/byte-layers/node/orm-lab && npm install typeorm
```

> ⚠️ **Le driver de TypeORM 1.** Les exemples écrits pour TypeORM 0.3 déclarent `type: "sqlite"`, qui utilise le paquet `sqlite3`. TypeORM 1 a retiré ce driver : `type: "sqlite"` lève `MissingDriverError: Wrong driver: "sqlite" given`. Pour SQLite, il prend `type: "better-sqlite3"` ; il ne sait pas utiliser `node:sqlite`.

Avec TypeScript, une entité TypeORM s'écrit souvent comme une classe à **décorateurs** (`@Entity()`, `@Column()`). En JavaScript, on décrit la même chose avec **`EntitySchema`** : un objet qui donne le nom de l'entité, sa table, ses colonnes et ses relations.

| Entité | Table | Colonnes | Relation |
|---|---|---|---|
| `Book` | `books` | `id` (nombre, clé primaire générée), `title`, `author` (textes) | `loans` : `one-to-many` vers `Loan`, côté inverse `book` |
| `Loan` | `loans` | `id`, `borrower`, et `loanedAt`, rangé dans la colonne `loaned_at` | `book` : `many-to-one` vers `Book`, colonne de jointure `book_id`, obligatoire |

🚧 **À écrire** : créez `typeorm/entities.js`, qui exporte `Book` et `Loan`, deux `new EntitySchema({ … })`. Le champ `loanedAt` prend `name: "loaned_at"`, le nom de sa colonne ; la relation `book` prend `joinColumn: { name: "book_id" }` et `nullable: false`.

```javascript
import { EntitySchema } from "typeorm";

export const Book = new EntitySchema({
  name: "Book",
  tableName: "books",
  columns: {
    id: { type: Number, primary: true, generated: true },
    // TODO : title et author, de type String
  },
  relations: {
    // TODO : loans, one-to-many vers "Loan", inverseSide "book"
  },
});

// TODO : export const Loan = new EntitySchema({ … })
```

📖 [Décrire une entité avec `EntitySchema`](https://typeorm.io/docs/entity/separating-entity-definition#defining-schemas) · [Les relations many-to-one et one-to-many](https://typeorm.io/docs/relations/many-to-one-one-to-many-relations)

```hint
Une relation s'écrit `book: { type: "many-to-one", target: "Book", joinColumn: { name: "book_id" }, nullable: false, inverseSide: "loans" }`. Les `target` sont des **noms** d'entités, en chaînes : les deux schémas se citent l'un l'autre sans import circulaire.
```

Le contrôle suivant charge `entities.js` et vérifie les deux entités, leurs tables, leurs colonnes et la relation `book` :

```verify
D=~/byte-layers/node/orm-lab
[ -d "$D/node_modules/typeorm" ] || { echo "TypeORM n'est pas installé : lancez npm install typeorm dans $D."; exit 1; }
[ -f "$D/typeorm/entities.js" ] || { echo "Il n'y a pas de typeorm/entities.js."; exit 1; }
cd "$D" && node --input-type=module <<'JS'
const { Book, Loan } = await import("./typeorm/entities.js");
const fail = (m) => { console.log(m); process.exit(1); };
if (!Book?.options || !Loan?.options) fail("entities.js doit exporter Book et Loan, deux new EntitySchema({ … }).");
if (Book.options.tableName !== "books" || Loan.options.tableName !== "loans") fail("Les tables doivent s'appeler books et loans (tableName).");
for (const c of ["id", "title", "author"]) if (!Book.options.columns?.[c]) fail(`Book n'a pas de colonne ${c}.`);
if (Loan.options.columns?.loanedAt?.name !== "loaned_at") fail("Le champ loanedAt de Loan doit prendre name: \"loaned_at\".");
const rel = Loan.options.relations?.book;
if (rel?.type !== "many-to-one" || rel?.target !== "Book") fail("Loan doit avoir une relation book, many-to-one vers \"Book\".");
if (rel?.joinColumn?.name !== "book_id") fail("La relation book doit prendre joinColumn: { name: \"book_id\" }.");
console.log("TypeORM est installé, et les deux entités sont décrites.");
JS
```

````solution
`typeorm/entities.js` :

```javascript
import { EntitySchema } from "typeorm";

export const Book = new EntitySchema({
  name: "Book",
  tableName: "books",
  columns: {
    id: { type: Number, primary: true, generated: true },
    title: { type: String },
    author: { type: String },
  },
  relations: {
    loans: { type: "one-to-many", target: "Loan", inverseSide: "book" },
  },
});

export const Loan = new EntitySchema({
  name: "Loan",
  tableName: "loans",
  columns: {
    id: { type: Number, primary: true, generated: true },
    borrower: { type: String },
    loanedAt: { type: String, name: "loaned_at" },
  },
  relations: {
    book: {
      type: "many-to-one",
      target: "Book",
      joinColumn: { name: "book_id" },
      nullable: false,
      inverseSide: "loans",
    },
  },
});
```

La même chose, écrite par une commande :

```bash
mkdir -p ~/byte-layers/node/orm-lab/typeorm && cat > ~/byte-layers/node/orm-lab/typeorm/entities.js <<'EOF'
import { EntitySchema } from "typeorm";

export const Book = new EntitySchema({
  name: "Book",
  tableName: "books",
  columns: {
    id: { type: Number, primary: true, generated: true },
    title: { type: String },
    author: { type: String },
  },
  relations: {
    loans: { type: "one-to-many", target: "Loan", inverseSide: "book" },
  },
});

export const Loan = new EntitySchema({
  name: "Loan",
  tableName: "loans",
  columns: {
    id: { type: Number, primary: true, generated: true },
    borrower: { type: String },
    loanedAt: { type: String, name: "loaned_at" },
  },
  relations: {
    book: {
      type: "many-to-one",
      target: "Book",
      joinColumn: { name: "book_id" },
      nullable: false,
      inverseSide: "loans",
    },
  },
});
EOF
```
````


## 03.2 - Relier les entités à la base : la DataSource

<!-- goal: configure -->

La **DataSource** relie les entités à la base : c'est le knexfile de TypeORM. Elle porte cinq options.

| Option | Ce qu'elle dit |
|---|---|
| `type` | le driver ; pour SQLite avec TypeORM 1, `"better-sqlite3"` (voir l'encadré de 03.1) |
| `database` | le fichier de la base, `typeorm.db`, à côté du `package.json` |
| `entities` | les schémas que TypeORM doit connaître |
| `migrations` | où trouver les fichiers de migration, par un motif de chemin |
| `logging` | le journal des requêtes : allumé quand la variable `SQL_LOG` vaut `1`, éteint sinon |

🚧 **À écrire** : créez `typeorm/data-source.js`, qui exporte par défaut une `new DataSource({ … })` avec ces cinq options.

```javascript
import { DataSource } from "typeorm";
import { Book, Loan } from "./entities.js";

export default new DataSource({
  // TODO : type, database, entities, migrations, logging
});
```

📖 [Les options communes d'une DataSource](https://typeorm.io/docs/data-source/data-source-options#common-data-source-options) · [Les options du driver better-sqlite3](https://typeorm.io/docs/drivers/sqlite#better-sqlite3-data-source-options)

```hint
Les migrations se donnent par un motif relatif au dossier du lab : `migrations: ["typeorm/migrations/*.js"]`. Le journal prend la liste des types à afficher, ou `false` : `logging: process.env.SQL_LOG === "1" ? ["query"] : false`.
```

> ⚠️ **Un seul export.** La commande `npx typeorm` charge ce fichier et refuse tout autre export que la DataSource : `Given data source file must contain only one export of DataSource instance`. Les entités vivent donc dans `entities.js`, et `data-source.js` n'exporte qu'elle.

Le contrôle suivant importe la DataSource, lit ses options avec et sans `SQL_LOG=1`, puis l'initialise :

```verify
D=~/byte-layers/node/orm-lab
[ -f "$D/typeorm/data-source.js" ] || { echo "Il n'y a pas de typeorm/data-source.js."; exit 1; }
cd "$D" || exit 1
check() {
  SQL_LOG=$1 node --input-type=module <<'JS'
const fail = (m) => { console.log(m); process.exit(1); };
const mod = await import("./typeorm/data-source.js");
const names = Object.keys(mod);
if (names.length !== 1 || names[0] !== "default") fail(`data-source.js doit avoir un seul export, par défaut ; il exporte : ${names.join(", ")}.`);
const ds = mod.default;
const o = ds?.options ?? {};
if (o.type !== "better-sqlite3") fail("type doit valoir \"better-sqlite3\" : le seul driver SQLite de TypeORM 1.");
if (!String(o.database ?? "").endsWith("typeorm.db")) fail("database doit désigner le fichier typeorm.db.");
if (!Array.isArray(o.entities) || o.entities.length !== 2) fail("entities doit lister les deux schémas, Book et Loan.");
if (!(o.migrations ?? []).some((m) => String(m).includes("typeorm/migrations"))) fail("migrations doit désigner les fichiers de typeorm/migrations.");
const on = o.logging === true || o.logging === "all" || (Array.isArray(o.logging) && o.logging.includes("query"));
if (process.env.SQL_LOG === "1" && !on) fail("Avec SQL_LOG=1, logging doit afficher les requêtes ([\"query\"]).");
if (process.env.SQL_LOG !== "1" && o.logging) fail("Sans SQL_LOG=1, logging doit valoir false.");
await ds.initialize();
for (const name of ["Book", "Loan"]) ds.getMetadata(name);
await ds.destroy();
JS
}
check 1 && check 0 || exit 1
echo "La DataSource charge les deux entités, et son journal suit SQL_LOG."
```

````solution
`typeorm/data-source.js` :

```javascript
import { DataSource } from "typeorm";
import { Book, Loan } from "./entities.js";

export default new DataSource({
  type: "better-sqlite3",
  database: "typeorm.db",
  entities: [Book, Loan],
  migrations: ["typeorm/migrations/*.js"],
  logging: process.env.SQL_LOG === "1" ? ["query"] : false,
});
```

La même chose, écrite par une commande :

```bash
mkdir -p ~/byte-layers/node/orm-lab/typeorm && cat > ~/byte-layers/node/orm-lab/typeorm/data-source.js <<'EOF'
import { DataSource } from "typeorm";
import { Book, Loan } from "./entities.js";

export default new DataSource({
  type: "better-sqlite3",
  database: "typeorm.db",
  entities: [Book, Loan],
  migrations: ["typeorm/migrations/*.js"],
  logging: process.env.SQL_LOG === "1" ? ["query"] : false,
});
EOF
```
````


## 03.3 - Générer la migration, et l'appliquer

<!-- goal: run -->

Avec Knex, vous avez écrit la migration. TypeORM la **génère** : il compare les entités au schéma réel de la base, et écrit le SQL qui manque. La base `typeorm.db` n'existe pas encore : il écrira tout.

```exec
cd ~/byte-layers/node/orm-lab && npx typeorm migration:generate typeorm/migrations/CreateBooksLoans -d typeorm/data-source.js -o --esm
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `migration:generate typeorm/migrations/CreateBooksLoans` | compare les entités à la base, et écrit la migration dans ce dossier, sous ce nom préfixé d'un horodatage |
> | `-d typeorm/data-source.js` | la DataSource à charger |
> | `-o` | écrit la migration en JavaScript plutôt qu'en TypeScript |
> | `--esm` | en module ES : sans lui, le fichier est en CommonJS et `migration:run` échoue sur `module is not defined in ES module scope` |

Ouvrez le fichier créé dans `typeorm/migrations/` : une classe avec `up` et `down`, et du SQL écrit par TypeORM. Pour poser la clé étrangère sur SQLite, il crée `loans`, puis une `temporary_loans` avec la contrainte, recopie, supprime et renomme : du SQL que personne n'aurait écrit à la main. Appliquez-la :

```exec
cd ~/byte-layers/node/orm-lab && npx typeorm migration:run -d typeorm/data-source.js
```

TypeORM affiche les requêtes, puis `Migration CreateBooksLoans… has been executed successfully.`. Sa table de suivi s'appelle `migrations` : un horodatage et un nom par migration, sans empreinte, comme Knex.

```acknowledge
La migration générée est appliquée
```


## 03.4 - Le repository avec TypeORM, à vous

<!-- goal: implement, run -->

Même contrat, moins guidé. Le module initialise la DataSource **une fois**, au chargement (un `await` au premier niveau d'un module ES), puis prend les repositories de TypeORM : `dataSource.getRepository("Book")` et `"Loan"`.

| Besoin | Où le trouver |
|---|---|
| lire avec tri et colonnes choisies | les options `select` et `order` de `find` |
| un seul livre, ou `null` | `findOne`, avec `where` |
| une recherche dans le titre | l'opérateur `Like`, importé de `typeorm` |
| créer | `save`, qui rend l'objet avec son `id` |
| un emprunt lié à un livre | `save`, la relation donnée par un objet qui porte l'`id` du livre |
| les emprunts avec leur livre | l'option `relations` de `find` |
| fermer | `destroy`, sur la DataSource |

🚧 **À écrire** : créez `typeorm/book-repository.js`, qui exporte `bookRepository` avec les sept opérations du contrat. `listLoans` rend des objets à plat, `{ id, borrower, loanedAt, title }`, comme les deux autres versions.

📖 [Les options de `find`](https://typeorm.io/docs/working-with-entity-manager/find-options#basic-options) · [L'API d'un repository TypeORM](https://typeorm.io/docs/working-with-entity-manager/repository-api#repository-api)

```hint
Le début : `import { Like } from "typeorm"; import dataSource from "./data-source.js"; await dataSource.initialize(); const books = dataSource.getRepository("Book"); const loans = dataSource.getRepository("Loan");`. Les appels : `books.find({ select: { id: true, title: true, author: true }, order: { title: "ASC" } })` ; `books.findOne({ select: …, where: { id } })` ; ``where: { title: Like(`%${text}%`) }`` ; `books.save({ title, author })` ; `loans.save({ book: { id: bookId }, borrower, loanedAt })` ; `loans.find({ relations: { book: true }, order: { id: "ASC" } })`, puis `rows.map((loan) => ({ id: loan.id, borrower: loan.borrower, loanedAt: loan.loanedAt, title: loan.book.title }))`.
```

Le contrôle suivant lance `check-repository.js typeorm` :

```verify
D=~/byte-layers/node/orm-lab
[ -f "$D/typeorm/book-repository.js" ] || { echo "Il n'y a pas de typeorm/book-repository.js."; exit 1; }
OUT=$(cd "$D" && node check-repository.js typeorm 2>&1) || { echo "Le contrôle de la version typeorm échoue :"; echo "$OUT" | grep -v "^ok"; exit 1; }
echo "$OUT" | tail -1
```

````solution
`typeorm/book-repository.js` :

```javascript
import { Like } from "typeorm";
import dataSource from "./data-source.js";

await dataSource.initialize();
const books = dataSource.getRepository("Book");
const loans = dataSource.getRepository("Loan");
const BOOK_FIELDS = { id: true, title: true, author: true };

export const bookRepository = {
  async findAll() {
    return books.find({ select: BOOK_FIELDS, order: { title: "ASC" } });
  },
  async findById(id) {
    return books.findOne({ select: BOOK_FIELDS, where: { id } });
  },
  async searchByTitle(text) {
    return books.find({ select: BOOK_FIELDS, where: { title: Like(`%${text}%`) }, order: { title: "ASC" } });
  },
  async create({ title, author }) {
    const { id } = await books.save({ title, author });
    return this.findById(id);
  },
  async lend(bookId, borrower) {
    const loanedAt = new Date().toISOString().slice(0, 10);
    const { id } = await loans.save({ book: { id: bookId }, borrower, loanedAt });
    return { id, bookId, borrower, loanedAt };
  },
  async listLoans() {
    const rows = await loans.find({ relations: { book: true }, order: { id: "ASC" } });
    return rows.map((loan) => ({
      id: loan.id,
      borrower: loan.borrower,
      loanedAt: loan.loanedAt,
      title: loan.book.title,
    }));
  },
  async close() {
    await dataSource.destroy();
  },
};
```

La même chose, écrite par une commande :

```bash
mkdir -p ~/byte-layers/node/orm-lab/typeorm && cat > ~/byte-layers/node/orm-lab/typeorm/book-repository.js <<'EOF'
import { Like } from "typeorm";
import dataSource from "./data-source.js";

await dataSource.initialize();
const books = dataSource.getRepository("Book");
const loans = dataSource.getRepository("Loan");
const BOOK_FIELDS = { id: true, title: true, author: true };

export const bookRepository = {
  async findAll() {
    return books.find({ select: BOOK_FIELDS, order: { title: "ASC" } });
  },
  async findById(id) {
    return books.findOne({ select: BOOK_FIELDS, where: { id } });
  },
  async searchByTitle(text) {
    return books.find({ select: BOOK_FIELDS, where: { title: Like(`%${text}%`) }, order: { title: "ASC" } });
  },
  async create({ title, author }) {
    const { id } = await books.save({ title, author });
    return this.findById(id);
  },
  async lend(bookId, borrower) {
    const loanedAt = new Date().toISOString().slice(0, 10);
    const { id } = await loans.save({ book: { id: bookId }, borrower, loanedAt });
    return { id, bookId, borrower, loanedAt };
  },
  async listLoans() {
    const rows = await loans.find({ relations: { book: true }, order: { id: "ASC" } });
    return rows.map((loan) => ({
      id: loan.id,
      borrower: loan.borrower,
      loanedAt: loan.loanedAt,
      title: loan.book.title,
    }));
  },
  async close() {
    await dataSource.destroy();
  },
};
EOF
```
````

Lancez le contrôle, le même que pour les deux autres versions :

```exec
cd ~/byte-layers/node/orm-lab && node check-repository.js typeorm
```

Huit `ok`, et `Le repository typeorm respecte le contrat.` : trois versions, un seul contrat.


## 03.5 - Compter les requêtes d'un N+1

<!-- goal: implement, run -->

🧪 **Expérience** : afficher chaque emprunt avec le titre de son livre, de deux façons. D'abord, quelques emprunts de plus dans `typeorm.db`, avec un petit seed qui passe par les repositories de TypeORM :

```exec
cat > ~/byte-layers/node/orm-lab/typeorm/seed.js <<'EOF'
import dataSource from "./data-source.js";

await dataSource.initialize();
const books = dataSource.getRepository("Book");
const loans = dataSource.getRepository("Loan");
const [dune, fondation, hyperion] = await books.save([
  { title: "Dune", author: "Frank Herbert" },
  { title: "Fondation", author: "Isaac Asimov" },
  { title: "Hypérion", author: "Dan Simmons" },
]);
await loans.save([
  { book: dune, borrower: "Ada Lovelace", loanedAt: "2026-11-02" },
  { book: hyperion, borrower: "Alan Turing", loanedAt: "2026-11-15" },
  { book: fondation, borrower: "Grace Hopper", loanedAt: "2026-11-20" },
  { book: dune, borrower: "Katherine Johnson", loanedAt: "2026-11-24" },
  { book: fondation, borrower: "Margaret Hamilton", loanedAt: "2026-11-28" },
]);
console.log(`${await loans.count()} emprunts dans typeorm.db`);
await dataSource.destroy();
EOF
cd ~/byte-layers/node/orm-lab && node typeorm/seed.js
```

Le programme `n-plus-one.js` lit les emprunts. Sans argument, il charge les emprunts avec le seul `id` de leur livre (`loadRelationIds`), puis le livre de chacun dans la boucle : c'est le **N+1**. Le bloc suivant l'écrit, sans la version `join` :

```exec
cat > ~/byte-layers/node/orm-lab/n-plus-one.js <<'EOF'
import dataSource from "./typeorm/data-source.js";

await dataSource.initialize();
const loans = dataSource.getRepository("Loan");
const books = dataSource.getRepository("Book");

if (process.argv[2] === "join") {
  // TODO : une seule requête — les emprunts avec leur livre, par une jointure,
  // puis la même ligne que dans la boucle pour chaque emprunt
} else {
  // Une requête pour les emprunts, puis une par emprunt pour son livre
  for (const loan of await loans.find({ loadRelationIds: true })) {
    const book = await books.findOneBy({ id: loan.book });
    console.log(`${loan.borrower} : ${book.title}`);
  }
}
await dataSource.destroy();
EOF
```

🚧 **À écrire** : complétez la branche `join` de `n-plus-one.js`. Elle demande les emprunts **avec** leur livre en une seule requête, puis affiche, pour chaque emprunt, la même ligne que la boucle.

📖 [L'option `relations` de `find`](https://typeorm.io/docs/working-with-entity-manager/find-options#basic-options)

```hint
`loans.find({ relations: { book: true } })` rend chaque emprunt avec son objet `book` déjà chargé : `loan.book.title` ne lance plus de requête.
```

Le contrôle suivant compare les lignes des deux versions, puis compte les `SELECT` de la version `join` :

```verify
D=~/byte-layers/node/orm-lab
[ -f "$D/n-plus-one.js" ] || { echo "Il n'y a pas de n-plus-one.js : lancez le bloc qui l'écrit."; exit 1; }
cd "$D" || exit 1
LOOP=$(node n-plus-one.js 2>&1) || { echo "La version boucle échoue :"; echo "$LOOP" | tail -3; exit 1; }
JOIN=$(node n-plus-one.js join 2>&1) || { echo "La version join échoue :"; echo "$JOIN" | tail -3; exit 1; }
[ -n "$JOIN" ] || { echo "La version join n'affiche rien : complétez sa branche."; exit 1; }
[ "$(echo "$LOOP" | sort)" = "$(echo "$JOIN" | sort)" ] || { echo "Les deux versions n'affichent pas les mêmes lignes."; exit 1; }
N=$(SQL_LOG=1 node n-plus-one.js join | grep -c 'query: SELECT')
[ "$N" -eq 1 ] || { echo "La version join envoie $N SELECT ; une seule requête est attendue."; exit 1; }
echo "La version join affiche les $(echo "$JOIN" | wc -l | tr -d ' ') emprunts en une seule requête."
```

````solution
`n-plus-one.js` :

```javascript
import dataSource from "./typeorm/data-source.js";

await dataSource.initialize();
const loans = dataSource.getRepository("Loan");
const books = dataSource.getRepository("Book");

if (process.argv[2] === "join") {
  // Une seule requête : les emprunts et leurs livres, par une jointure
  for (const loan of await loans.find({ relations: { book: true } })) {
    console.log(`${loan.borrower} : ${loan.book.title}`);
  }
} else {
  // Une requête pour les emprunts, puis une par emprunt pour son livre
  for (const loan of await loans.find({ loadRelationIds: true })) {
    const book = await books.findOneBy({ id: loan.book });
    console.log(`${loan.borrower} : ${book.title}`);
  }
}
await dataSource.destroy();
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/node/orm-lab/n-plus-one.js <<'EOF'
import dataSource from "./typeorm/data-source.js";

await dataSource.initialize();
const loans = dataSource.getRepository("Loan");
const books = dataSource.getRepository("Book");

if (process.argv[2] === "join") {
  // Une seule requête : les emprunts et leurs livres, par une jointure
  for (const loan of await loans.find({ relations: { book: true } })) {
    console.log(`${loan.borrower} : ${loan.book.title}`);
  }
} else {
  // Une requête pour les emprunts, puis une par emprunt pour son livre
  for (const loan of await loans.find({ loadRelationIds: true })) {
    const book = await books.findOneBy({ id: loan.book });
    console.log(`${loan.borrower} : ${book.title}`);
  }
}
await dataSource.destroy();
EOF
```
````

Lancez les deux versions avec le journal des requêtes, et comptez les `SELECT` envoyés :

```exec
cd ~/byte-layers/node/orm-lab && echo "boucle : $(SQL_LOG=1 node n-plus-one.js | grep -c 'query: SELECT') requêtes" && echo "jointure : $(SQL_LOG=1 node n-plus-one.js join | grep -c 'query: SELECT') requête(s)"
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `SQL_LOG=1 node n-plus-one.js` | lance le programme avec le journal des requêtes allumé : chaque SQL s'affiche sur une ligne `query: …` |
> | `\| grep -c 'query: SELECT'` | compte les lignes du journal qui sont des `SELECT` |
> | `$( … )` dans `echo` | remplace la commande par ce qu'elle affiche, ici le nombre compté |

Dans le fil du lab, `typeorm.db` compte **sept** emprunts : les cinq du seed, plus un par lancement du contrôle de 03.4 (le contrôle, puis la commande qui le suit). La boucle envoie donc **8** requêtes : une pour la liste, puis une par emprunt. Si vous avez lancé le contrôle plus souvent, le seed a affiché le nombre : N emprunts, N + 1 requêtes. La jointure n'en envoie **qu'une**. Les deux affichent la même chose. Lancez `SQL_LOG=1 node n-plus-one.js join` seul pour lire la requête : un `INNER JOIN "books"`, avec des alias comme `"Loan__Loan_book"."title"`.

```acknowledge
J'ai compté les requêtes des deux versions
```
