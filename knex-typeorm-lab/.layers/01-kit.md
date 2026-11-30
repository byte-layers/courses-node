---
title: "01 - Le kit : le repository node:sqlite et son contrôle"
description: "Créer le projet, poser le repository de livres et d'emprunts écrit avec node:sqlite et le programme check-repository.js qui contrôle son contrat, puis lancer le contrôle sur cette première version."
---

Cette étape pose l'étalon : la version `node:sqlite` du repository, et le programme qui la contrôle. Elle est entièrement un **support** : un seul bloc, qui se lance avec ▶.

## 01.1 - Créer le projet et poser le kit

Le lab demande Node 24 (`node -v` affiche votre version), et le contrôle de la section 02.1 le vérifie. Il est testé avec Node 24.18.

Le bloc suivant crée le projet en **modules ES**, y pose le kit, puis lance le contrôle sur la version `node:sqlite`. Le kit tient en trois fichiers : `sqlite/schema.sql` crée les deux tables si elles manquent ; `sqlite/book-repository.js` est un repository écrit avec `node:sqlite`, aux opérations `async` ; `check-repository.js <dossier>` importe le repository d'un dossier et contrôle son contrat.

```exec
mkdir -p ~/byte-layers/node/orm-lab/sqlite && cd ~/byte-layers/node/orm-lab && npm init -y && npm pkg set type=module
cat > sqlite/schema.sql <<'EOF'
CREATE TABLE IF NOT EXISTS books (
  id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  author TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS loans (
  id INTEGER PRIMARY KEY,
  book_id INTEGER NOT NULL REFERENCES books (id),
  borrower TEXT NOT NULL,
  loaned_at TEXT NOT NULL
);
EOF
cat > sqlite/book-repository.js <<'EOF'
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

// Une connexion pour tout le module, et le schéma créé s'il manque
const db = new DatabaseSync(join(import.meta.dirname, "..", "sqlite.db"));
db.exec(readFileSync(join(import.meta.dirname, "schema.sql"), "utf8"));

const BOOK = "SELECT id, title, author FROM books";
const statements = {
  findAll: db.prepare(`${BOOK} ORDER BY title`),
  findById: db.prepare(`${BOOK} WHERE id = ?`),
  searchByTitle: db.prepare(`${BOOK} WHERE title LIKE '%' || ? || '%' ORDER BY title`),
  insertBook: db.prepare("INSERT INTO books (title, author) VALUES (?, ?)"),
  insertLoan: db.prepare("INSERT INTO loans (book_id, borrower, loaned_at) VALUES (?, ?, ?)"),
  listLoans: db.prepare(`
    SELECT loans.id, loans.borrower, loans.loaned_at AS loanedAt, books.title
    FROM loans JOIN books ON books.id = loans.book_id
    ORDER BY loans.id`),
};

export const bookRepository = {
  async findAll() {
    return statements.findAll.all();
  },
  async findById(id) {
    return statements.findById.get(id) ?? null;
  },
  async searchByTitle(text) {
    return statements.searchByTitle.all(text);
  },
  async create({ title, author }) {
    const { lastInsertRowid } = statements.insertBook.run(title, author);
    return this.findById(Number(lastInsertRowid));
  },
  async lend(bookId, borrower) {
    const loanedAt = new Date().toISOString().slice(0, 10);
    const { lastInsertRowid } = statements.insertLoan.run(bookId, borrower, loanedAt);
    return { id: Number(lastInsertRowid), bookId, borrower, loanedAt };
  },
  async listLoans() {
    return statements.listLoans.all();
  },
  async close() {
    db.close();
  },
};
EOF
cat > check-repository.js <<'EOF'
// Contrôle le contrat du repository d'un dossier : node check-repository.js sqlite
const folder = process.argv[2];
if (!folder) {
  console.error("Usage : node check-repository.js <dossier>, par exemple sqlite, knex ou typeorm");
  process.exit(2);
}
const { bookRepository: repo } = await import(`./${folder}/book-repository.js`);

let failures = 0;
function check(label, ok) {
  console.log(`${ok ? "ok  " : "ÉCHEC"} ${label}`);
  if (!ok) failures++;
}

const tag = `contrôle ${Date.now()}`;
try {
  const book = await repo.create({ title: `Le livre du ${tag}`, author: "Ada Lovelace" });
  check("create rend le livre créé, avec son id", Number.isInteger(book?.id) && book.title === `Le livre du ${tag}`);

  const found = await repo.findById(book.id);
  check("findById le retrouve", found?.title === book.title && found?.author === "Ada Lovelace");
  check("findById rend null pour un id inconnu", (await repo.findById(999999999)) === null);

  const all = await repo.findAll();
  const titles = all.map((b) => b.title);
  check("findAll le contient, triés par titre", titles.includes(book.title) && titles.join("\n") === [...titles].sort((a, b) => (a < b ? -1 : a > b ? 1 : 0)).join("\n"));

  const hits = await repo.searchByTitle(tag);
  check("searchByTitle le trouve par un morceau du titre", hits.length === 1 && hits[0].id === book.id);
  check("searchByTitle résiste à une injection", (await repo.searchByTitle("' OR 1=1 --")).length === 0);

  const loan = await repo.lend(book.id, "Grace Hopper");
  check("lend rend l'emprunt, avec son id", Number.isInteger(loan?.id) && loan.borrower === "Grace Hopper");

  const loans = await repo.listLoans();
  const mine = loans.find((l) => l.id === loan.id);
  check("listLoans donne le titre du livre emprunté", mine?.title === book.title && mine?.borrower === "Grace Hopper" && typeof mine?.loanedAt === "string");
} catch (error) {
  console.log(`ÉCHEC le repository lève une erreur : ${error.message}`);
  failures++;
} finally {
  await repo.close?.();
}
console.log(failures === 0 ? `Le repository ${folder} respecte le contrat.` : `${failures} contrôle(s) en échec.`);
process.exitCode = failures === 0 ? 0 : 1;
EOF
node check-repository.js sqlite
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `mkdir -p … && npm init -y && npm pkg set type=module` | crée le dossier du projet et son `package.json`, en modules ES |
> | `cat > sqlite/schema.sql <<'EOF'` … `EOF` | écrit dans le fichier tout le texte jusqu'à la ligne `EOF` ; les guillemets autour du premier `EOF` empêchent le shell d'interpréter `$` et `` ` `` |
> | les deux `cat > …` suivants | écrivent de la même façon le repository et le programme de contrôle |
> | `` import(`./${folder}/book-repository.js`) `` | dans `check-repository.js`, un `import` dynamique : le dossier à contrôler se choisit au lancement |
> | `node check-repository.js sqlite` | contrôle la version `node:sqlite` |

Le bloc finit par huit lignes `ok`, puis `Le repository sqlite respecte le contrat.`. Le contrôle ajoute un livre et un emprunt à chaque lancement, dans `sqlite.db` : vous pouvez le relancer autant de fois que vous voulez.

```acknowledge
La version node:sqlite respecte le contrat
```
