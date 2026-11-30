---
title: "02 - Le repository avec Knex"
description: "Installer Knex et le driver better-sqlite3, écrire le knexfile d'un projet en modules ES, la migration des deux tables et un seed, les lancer, puis réécrire le repository avec le query builder et le contrôler."
---

Knex est un **query builder** : vous enchaînez des appels de fonctions, il écrit le SQL du dialecte de la base. Il apporte aussi ses **migrations** et ses **seeds** (des données de départ), pilotés par une commande, `npx knex`. Les trois sections sont des **objectifs**.

## 02.1 - Installer Knex, et écrire le knexfile

<!-- goal: install, configure -->

Knex ne parle pas lui-même à SQLite : il passe par un **driver**. Knex 3 ne sait pas utiliser `node:sqlite` ; il prend `better-sqlite3`, un paquet qui compile SQLite pour Node à l'installation. Installez les deux :

```exec
cd ~/byte-layers/node/orm-lab && npm install knex better-sqlite3@12
```

> ⚠️ **Pourquoi `better-sqlite3@12`.** La dernière version est la 13, mais TypeORM 1.1, installé à l'étape 03, n'accepte que la 12 (`peerOptional better-sqlite3@^12`). Avec la 13, le `npm install typeorm` de l'étape suivante échoue sur `ERESOLVE … Conflicting peer dependency: better-sqlite3@12.11.1`. Fixer la version 12 dès maintenant sert les deux outils. npm 11 peut aussi afficher un avertissement sur les scripts d'installation (`allow-scripts`) : l'installation de `better-sqlite3` passe quand même.

La commande `npx knex` lit sa configuration dans un **knexfile**, `knexfile.js` à la racine du projet. Il exporte un objet :

| Clé | Ce qu'elle doit dire ici |
|---|---|
| `client` | le driver : `better-sqlite3` |
| `connection` | le fichier de base, `knex.db` à la racine du projet |
| `useNullAsDefault` | activée : SQLite la demande pour les colonnes absentes d'un `INSERT`, sinon Knex affiche un avertissement |
| `migrations` | le dossier `knex/migrations`, des fichiers `.mjs` créés et lus (voir l'encadré) |
| `seeds` | la même chose, avec le dossier `knex/seeds` |

> ⚠️ **Knex et les modules ES.** Sans `extension: "mjs"`, `npx knex migrate:make` écrit une migration en CommonJS (`exports.up = …`), qui échoue dans un projet `"type": "module"`. Et sans `loadExtensions: [".mjs"]`, Knex **ignore** les fichiers `.mjs` : `migrate:latest` répond `Already up to date` sans rien faire.

🚧 **À écrire** : créez `knexfile.js`, qui exporte par défaut (`export default`) un objet avec ces cinq clés.

📖 [Les options de configuration de Knex](https://knexjs.org/guide/#configuration-options) · [Le knexfile](https://knexjs.org/guide/migrations.html#knexfile-js) · [Knex et les modules ES](https://knexjs.org/guide/migrations.html#ecmascript-modules-esm-interoperability)

```hint
`connection: { filename: "./knex.db" }`, et pour les migrations `{ directory: "./knex/migrations", extension: "mjs", loadExtensions: [".mjs"] }`. Les chemins partent du dossier où vous lancez `npx knex`, la racine du projet.
```

Le contrôle suivant vérifie votre version de Node, les deux paquets installés, puis charge votre knexfile :

```verify
node -e 'process.exit(Number(process.versions.node.split(".")[0]) >= 24 ? 0 : 1)' || { echo "Node $(node -v) est trop ancien : installez Node 24 (LTS) depuis nodejs.org ou avec nvm (nvm install 24)."; exit 1; }
D=~/byte-layers/node/orm-lab
[ -d "$D/node_modules/knex" ] || { echo "Knex n'est pas installé : lancez npm install knex better-sqlite3@12 dans $D."; exit 1; }
V=$(node -p "require('$D/node_modules/better-sqlite3/package.json').version" 2>/dev/null) || { echo "better-sqlite3 n'est pas installé."; exit 1; }
case "$V" in 12.*) ;; *) echo "better-sqlite3 est en version $V : installez better-sqlite3@12, la seule que TypeORM 1.1 accepte."; exit 1;; esac
[ -f "$D/knexfile.js" ] || { echo "Il n'y a pas de knexfile.js dans $D."; exit 1; }
cd "$D" && node --input-type=module <<'JS'
const { default: c } = await import("./knexfile.js");
const fail = (m) => { console.log(m); process.exit(1); };
if (!c) fail("knexfile.js n'a pas d'export default.");
if (c.client !== "better-sqlite3") fail(`client vaut ${c.client} : on attend "better-sqlite3".`);
const { resolve } = await import("node:path");
if (!c.connection?.filename || resolve(c.connection.filename) !== resolve("knex.db")) fail("connection doit désigner le fichier knex.db à la racine du projet : { filename: \"./knex.db\" }.");
if (!c.migrations?.directory || resolve(c.migrations.directory) !== resolve("knex/migrations")) fail("migrations.directory doit désigner le dossier knex/migrations.");
if (!c.seeds?.directory || resolve(c.seeds.directory) !== resolve("knex/seeds")) fail("seeds.directory doit désigner le dossier knex/seeds.");
if (!c.migrations?.loadExtensions?.includes(".mjs")) fail("migrations.loadExtensions doit contenir \".mjs\" : sans lui, Knex ignore les migrations .mjs.");
if (c.migrations?.extension !== "mjs") fail("migrations.extension doit valoir \"mjs\".");
if (!c.seeds?.loadExtensions?.includes(".mjs")) fail("seeds.loadExtensions doit contenir \".mjs\".");
console.log("Knex est installé et configuré pour un projet en modules ES.");
JS
```

````solution
`knexfile.js` :

```javascript
export default {
  client: "better-sqlite3",
  connection: { filename: "./knex.db" },
  useNullAsDefault: true,
  migrations: { directory: "./knex/migrations", extension: "mjs", loadExtensions: [".mjs"] },
  seeds: { directory: "./knex/seeds", extension: "mjs", loadExtensions: [".mjs"] },
};
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/node/orm-lab/knexfile.js <<'EOF'
export default {
  client: "better-sqlite3",
  connection: { filename: "./knex.db" },
  useNullAsDefault: true,
  migrations: { directory: "./knex/migrations", extension: "mjs", loadExtensions: [".mjs"] },
  seeds: { directory: "./knex/seeds", extension: "mjs", loadExtensions: [".mjs"] },
};
EOF
```
````


## 02.2 - La migration et le seed

<!-- goal: implement, run -->

Une migration Knex est un module qui exporte deux fonctions : `up(knex)` fait évoluer le schéma, `down(knex)` le défait. Le schéma s'écrit avec le **schema builder**, `knex.schema.createTable(nom, (table) => { … })` :

| Appel | Colonne créée |
|---|---|
| `table.increments("id")` | un entier, clé primaire, numéroté par la base |
| `table.string("title").notNullable()` | un texte court, obligatoire |
| `table.integer("book_id").notNullable().references("id").inTable("books")` | un entier obligatoire, clé étrangère vers `books.id` |

`npx knex migrate:make create_books_loans` crée un fichier vide dans `knex/migrations`, préfixé d'un horodatage (`20261130101500_create_books_loans.mjs`). Ici, vous le nommez vous-même : Knex applique les fichiers par ordre de nom.

Le **seed**, donné, remplit la base de départ. Il vide les tables, insère trois livres, puis deux emprunts qui pointent vers les `id` que la base vient de donner. Il n'écrit **aucun `id` lui-même** : `.returning("id")` les relit. Le bloc suivant l'écrit :

```exec
mkdir -p ~/byte-layers/node/orm-lab/knex/seeds && cat > ~/byte-layers/node/orm-lab/knex/seeds/01_books.mjs <<'EOF'
export async function seed(knex) {
  await knex("loans").del();
  await knex("books").del();
  const [dune, fondation] = await knex("books")
    .insert([
      { title: "Dune", author: "Frank Herbert" },
      { title: "Fondation", author: "Isaac Asimov" },
      { title: "Hypérion", author: "Dan Simmons" },
    ])
    .returning("id");
  await knex("loans").insert([
    { book_id: dune.id, borrower: "Ada Lovelace", loaned_at: "2026-11-02" },
    { book_id: fondation.id, borrower: "Alan Turing", loaned_at: "2026-11-15" },
  ]);
}
EOF
```

🚧 **À écrire** : créez `knex/migrations/001_create_books_loans.mjs`. `up` crée `books` (`id`, `title`, `author`) puis `loans` (`id`, `book_id` vers `books`, `borrower`, `loaned_at`), toutes les colonnes obligatoires ; `down` supprime `loans` puis `books`.

📖 [`createTable`](https://knexjs.org/guide/schema-builder.html#createtable) · [`increments`](https://knexjs.org/guide/schema-builder.html#increments) · [`string`](https://knexjs.org/guide/schema-builder.html#string) · [`references`](https://knexjs.org/guide/schema-builder.html#references) · [`notNullable`](https://knexjs.org/guide/schema-builder.html#notnullable)

```hint
`export async function up(knex) { await knex.schema.createTable("books", (table) => { … }); await knex.schema.createTable("loans", …); }`. `loans` se crée après `books`, puisqu'elle y fait référence ; `down` les supprime dans l'ordre inverse, avec `knex.schema.dropTable`.
```

Le contrôle suivant copie le knexfile et le dossier `knex` dans un dossier temporaire, y lance la migration et le seed sur une base neuve, puis regarde les tables :

```verify
D=~/byte-layers/node/orm-lab
[ -f "$D/knex/migrations/001_create_books_loans.mjs" ] || { echo "Il n'y a pas de knex/migrations/001_create_books_loans.mjs."; exit 1; }
T=$(mktemp -d) && cp -R "$D/knexfile.js" "$D/package.json" "$D/knex" "$T/" && ln -s "$D/node_modules" "$T/node_modules" && cd "$T" || exit 1
OUT=$(npx knex migrate:latest 2>&1 && npx knex seed:run 2>&1) || { echo "La migration ou le seed échoue sur une base neuve :"; echo "$OUT" | tail -5; exit 1; }
node --input-type=module <<'JS' || exit 1
import { DatabaseSync } from "node:sqlite";
const db = new DatabaseSync("knex.db");
const fail = (m) => { console.log(m); process.exit(1); };
const tables = db.prepare("SELECT name FROM sqlite_master WHERE type = 'table'").all().map((t) => t.name);
for (const t of ["books", "loans", "knex_migrations"]) if (!tables.includes(t)) fail(`Après la migration, la table ${t} manque.`);
const fk = db.prepare("SELECT \"table\" FROM pragma_foreign_key_list('loans')").get();
if (fk?.table !== "books") fail("loans.book_id n'est pas une clé étrangère vers books : vérifiez .references(\"id\").inTable(\"books\").");
const n = db.prepare("SELECT count(*) AS n FROM books").get().n;
if (n < 3) fail(`Après le seed, books a ${n} ligne(s) : on en attend 3.`);
JS
rm -rf "$T"
echo "La migration Knex crée les deux tables, et le seed les remplit."
```

````solution
`knex/migrations/001_create_books_loans.mjs` :

```javascript
export async function up(knex) {
  await knex.schema.createTable("books", (table) => {
    table.increments("id");
    table.string("title").notNullable();
    table.string("author").notNullable();
  });
  await knex.schema.createTable("loans", (table) => {
    table.increments("id");
    table.integer("book_id").notNullable().references("id").inTable("books");
    table.string("borrower").notNullable();
    table.string("loaned_at").notNullable();
  });
}

export async function down(knex) {
  await knex.schema.dropTable("loans");
  await knex.schema.dropTable("books");
}
```

La même chose, écrite par une commande :

```bash
mkdir -p ~/byte-layers/node/orm-lab/knex/migrations && cat > ~/byte-layers/node/orm-lab/knex/migrations/001_create_books_loans.mjs <<'EOF'
export async function up(knex) {
  await knex.schema.createTable("books", (table) => {
    table.increments("id");
    table.string("title").notNullable();
    table.string("author").notNullable();
  });
  await knex.schema.createTable("loans", (table) => {
    table.increments("id");
    table.integer("book_id").notNullable().references("id").inTable("books");
    table.string("borrower").notNullable();
    table.string("loaned_at").notNullable();
  });
}

export async function down(knex) {
  await knex.schema.dropTable("loans");
  await knex.schema.dropTable("books");
}
EOF
```
````

Lancez la migration, puis le seed, depuis la racine du projet où se trouve le knexfile :

```exec
cd ~/byte-layers/node/orm-lab && npx knex migrate:latest && npx knex seed:run
```

Knex affiche `Batch 1 run: 1 migrations`, puis `Ran 1 seed files`. Sa table de suivi s'appelle `knex_migrations` : elle note le **nom** de chaque fichier et un numéro de lot (*batch*), sans empreinte : un fichier modifié après coup n'est pas détecté. `npx knex migrate:rollback` défait le dernier lot, avec les fonctions `down`.


## 02.3 - Le repository avec le query builder

<!-- goal: implement, run -->

Le repository Knex garde le contrat exact de la version `node:sqlite`, mais n'écrit plus de SQL : il crée une instance avec `knexFactory(config)`, puis construit chaque requête. Les appels utiles :

| Opération | Appels Knex |
|---|---|
| `findAll` | `knex("books").select(["id", "title", "author"]).orderBy("title")` |
| `findById` | `….where({ id }).first()`, qui rend `undefined` sans ligne : `?? null` donne le `null` du contrat |
| `searchByTitle` | `….whereLike("title", `` `%${text}%` ``)`, la valeur part en paramètre |
| `create`, `lend` | `knex("books").insert({ … }).returning("id")`, qui rend `[{ id }]` |
| `listLoans` | `knex("loans").join("books", "books.id", "loans.book_id")`, et l'alias `"loans.loaned_at as loanedAt"` dans le `select` |
| `close` | `knex.destroy()` |

🚧 **À écrire** : créez `knex/book-repository.js`, avec ce début :

```javascript
import knexFactory from "knex";
import config from "../knexfile.js";

const knex = knexFactory(config);
const BOOK_COLUMNS = ["id", "title", "author"];

export const bookRepository = {
  // TODO : les sept opérations du contrat, toutes async
};
```

📖 [`select`](https://knexjs.org/guide/query-builder.html#select) · [`first`](https://knexjs.org/guide/query-builder.html#first) · [`whereLike`](https://knexjs.org/guide/query-builder.html#wherelike) · [`insert`](https://knexjs.org/guide/query-builder.html#insert) et [`returning`](https://knexjs.org/guide/query-builder.html#returning) · [`join`](https://knexjs.org/guide/query-builder.html#join) · [`orderBy`](https://knexjs.org/guide/query-builder.html#orderby)

```hint
`create` : `const [{ id }] = await knex("books").insert({ title, author }).returning("id"); return this.findById(id);`. `lend` insère dans `loans` les colonnes `book_id`, `borrower`, `loaned_at`, et rend l'objet `{ id, bookId, borrower, loanedAt }` du contrat.
```

Le contrôle suivant vérifie que le repository n'utilise plus `node:sqlite`, puis lance `check-repository.js knex` :

```verify
D=~/byte-layers/node/orm-lab
[ -f "$D/knex/book-repository.js" ] || { echo "Il n'y a pas de knex/book-repository.js."; exit 1; }
grep -q "DatabaseSync\|prepare(" "$D/knex/book-repository.js" && { echo "knex/book-repository.js utilise encore node:sqlite : passez par knex."; exit 1; }
OUT=$(cd "$D" && node check-repository.js knex 2>&1) || { echo "Le contrôle de la version knex échoue :"; echo "$OUT" | grep -v "^ok"; exit 1; }
echo "$OUT" | tail -1
```

````solution
`knex/book-repository.js` :

```javascript
import knexFactory from "knex";
import config from "../knexfile.js";

const knex = knexFactory(config);
const BOOK_COLUMNS = ["id", "title", "author"];

export const bookRepository = {
  async findAll() {
    return knex("books").select(BOOK_COLUMNS).orderBy("title");
  },
  async findById(id) {
    return (await knex("books").select(BOOK_COLUMNS).where({ id }).first()) ?? null;
  },
  async searchByTitle(text) {
    return knex("books").select(BOOK_COLUMNS).whereLike("title", `%${text}%`).orderBy("title");
  },
  async create({ title, author }) {
    const [{ id }] = await knex("books").insert({ title, author }).returning("id");
    return this.findById(id);
  },
  async lend(bookId, borrower) {
    const loanedAt = new Date().toISOString().slice(0, 10);
    const [{ id }] = await knex("loans")
      .insert({ book_id: bookId, borrower, loaned_at: loanedAt })
      .returning("id");
    return { id, bookId, borrower, loanedAt };
  },
  async listLoans() {
    return knex("loans")
      .join("books", "books.id", "loans.book_id")
      .select("loans.id", "loans.borrower", "loans.loaned_at as loanedAt", "books.title")
      .orderBy("loans.id");
  },
  async close() {
    await knex.destroy();
  },
};
```

La même chose, écrite par une commande :

```bash
mkdir -p ~/byte-layers/node/orm-lab/knex && cat > ~/byte-layers/node/orm-lab/knex/book-repository.js <<'EOF'
import knexFactory from "knex";
import config from "../knexfile.js";

const knex = knexFactory(config);
const BOOK_COLUMNS = ["id", "title", "author"];

export const bookRepository = {
  async findAll() {
    return knex("books").select(BOOK_COLUMNS).orderBy("title");
  },
  async findById(id) {
    return (await knex("books").select(BOOK_COLUMNS).where({ id }).first()) ?? null;
  },
  async searchByTitle(text) {
    return knex("books").select(BOOK_COLUMNS).whereLike("title", `%${text}%`).orderBy("title");
  },
  async create({ title, author }) {
    const [{ id }] = await knex("books").insert({ title, author }).returning("id");
    return this.findById(id);
  },
  async lend(bookId, borrower) {
    const loanedAt = new Date().toISOString().slice(0, 10);
    const [{ id }] = await knex("loans")
      .insert({ book_id: bookId, borrower, loaned_at: loanedAt })
      .returning("id");
    return { id, bookId, borrower, loanedAt };
  },
  async listLoans() {
    return knex("loans")
      .join("books", "books.id", "loans.book_id")
      .select("loans.id", "loans.borrower", "loans.loaned_at as loanedAt", "books.title")
      .orderBy("loans.id");
  },
  async close() {
    await knex.destroy();
  },
};
EOF
```
````

Lancez le même contrôle que pour la version `node:sqlite` :

```exec
cd ~/byte-layers/node/orm-lab && node check-repository.js knex
```

Huit `ok`, et `Le repository knex respecte le contrat.`. 🧪 Pour voir le SQL que Knex écrit, ajoutez `.toSQL()` à une requête dans un `node -e`, ou `debug: true` dans le knexfile : `whereLike` donne ``select `id`, `title`, `author` from `books` where `title` like ? order by `title` asc``, avec la valeur à part.

