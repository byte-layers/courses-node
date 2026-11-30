---
title: "01 - Écrire l'outil de migrations"
description: "Créer le projet et ses deux premières migrations SQL, puis écrire migrate.js : une table migrations qui note les fichiers appliqués, la lecture du dossier dans l'ordre, une transaction par migration. Le lancer deux fois."
---

Cette étape pose les deux premières migrations, puis vous écrivez l'outil qui les applique. La première section est un **support** : chaque bloc se lance avec ▶. La seconde est un **objectif**.

## 01.1 - Créer le projet et les deux premières migrations

`node:sqlite` est livré avec Node 22.5 et plus ; ce lab demande Node 24 (`node -v` affiche votre version), et le contrôle de la section 01.2 le vérifie. Il est testé avec Node 24.18.

Créez le dossier du projet et son dossier `migrations/`, un `package.json`, et passez le projet en **modules ES** :

```exec
mkdir -p ~/byte-layers/node/migrations-lab/migrations && cd ~/byte-layers/node/migrations-lab && npm init -y && npm pkg set type=module
```

La première migration, `001-create.sql`, crée les deux tables et deux livres. La seconde, `002-add-isbn.sql`, ajoute une colonne `isbn` aux livres et remplit celui de Dune. Le numéro en tête du nom fixe l'**ordre** : les fichiers s'appliquent par ordre alphabétique, et `001` passe avant `002`.

```exec
cat > ~/byte-layers/node/migrations-lab/migrations/001-create.sql <<'EOF'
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
  ('Fondation', 'Isaac Asimov');
EOF
cat > ~/byte-layers/node/migrations-lab/migrations/002-add-isbn.sql <<'EOF'
ALTER TABLE books ADD COLUMN isbn TEXT;

UPDATE books SET isbn = '9782266320481' WHERE title = 'Dune';
EOF
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cat > …/001-create.sql` | écrit ce que `cat` reçoit dans le fichier, créé ou remplacé |
> | `<<'EOF'` … `EOF` | donne à `cat` tout le texte jusqu'à la ligne `EOF` ; les guillemets autour du premier `EOF` empêchent le shell d'interpréter `$` et `` ` `` dans le texte |

Une migration ne commence pas par `DROP TABLE` : elle fait passer la base d'un état au suivant, elle ne la recrée pas.

```acknowledge
Les deux premières migrations sont écrites
```


## 01.2 - Écrire `migrate.js`, et le lancer

<!-- goal: implement, run -->

`migrate.js` ouvre `library.db`, puis fait quatre choses, dans cet ordre :

| Partie | Ce qu'elle fait |
|---|---|
| 1. la table de suivi | `CREATE TABLE IF NOT EXISTS migrations (name TEXT PRIMARY KEY, applied_at TEXT NOT NULL)` : un nom de fichier et une date par migration appliquée |
| 2. les fichiers | la liste des `.sql` du dossier `migrations/`, **triée** |
| 3. le déjà fait | un `Set` des noms lus dans la table `migrations` |
| 4. le reste | pour chaque fichier absent du `Set` : `BEGIN`, le SQL du fichier, la ligne dans `migrations`, `COMMIT`, et `Appliquée : <nom>` ; en cas d'erreur, `ROLLBACK`, `Échec de <nom> : <message>` et une sortie en code `1` |

À la fin, il affiche `<n> migration(s) appliquée(s).`, ou `Base à jour, rien à appliquer.` s'il n'y avait rien à faire. La **transaction** fait que le SQL du fichier et la ligne de la table de suivi passent **ensemble**, ou pas du tout.

🚧 **À écrire** : créez `migrate.js` à partir de ce squelette, et complétez les parties 2 à 4.

```javascript
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

const MIGRATIONS_DIR = join(import.meta.dirname, "migrations");
const db = new DatabaseSync(join(import.meta.dirname, "library.db"));

// 1. La table qui note ce qui est appliqué
db.exec(`CREATE TABLE IF NOT EXISTS migrations (
  name TEXT PRIMARY KEY,
  applied_at TEXT NOT NULL
)`);

// 2. TODO : les fichiers .sql du dossier, triés
// 3. TODO : le Set des noms déjà notés dans la table migrations
// 4. TODO : appliquer les autres, chacun entre BEGIN et COMMIT, avec ROLLBACK en cas d'erreur
```

📖 [`fs.readdirSync`](https://nodejs.org/docs/latest-v24.x/api/fs.html#fsreaddirsyncpath-options) · [`fs.readFileSync`](https://nodejs.org/docs/latest-v24.x/api/fs.html#fsreadfilesyncpath-options) · [`database.exec(sql)`](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#databaseexecsql) · [Les transactions dans SQLite](https://www.sqlite.org/lang_transaction.html)

```hint
`readdirSync(MIGRATIONS_DIR).filter((f) => f.endsWith(".sql")).sort()` donne les noms dans l'ordre. Le `Set` : `new Set(db.prepare("SELECT name FROM migrations").all().map((row) => row.name))`. Dans la boucle, un `try` autour de `db.exec(sql)` et de l'`INSERT INTO migrations`, suivis de `db.exec("COMMIT")` ; le `catch` lance `db.exec("ROLLBACK")` puis `process.exit(1)`.
```

Le contrôle suivant vérifie votre version de Node, puis copie `migrate.js` et les deux migrations dans un dossier temporaire, et y lance l'outil deux fois, sur une base neuve :

```verify
node -e 'process.exit(Number(process.versions.node.split(".")[0]) >= 24 ? 0 : 1)' || { echo "Node $(node -v) est trop ancien : installez Node 24 (LTS) depuis nodejs.org ou avec nvm (nvm install 24)."; exit 1; }
D=~/byte-layers/node/migrations-lab
[ -f "$D/migrate.js" ] || { echo "Il n'y a pas de migrate.js dans $D."; exit 1; }
T=$(mktemp -d) && cp -R "$D/migrate.js" "$D/package.json" "$D/migrations" "$T/" && cd "$T" || exit 1
for f in "$T"/migrations/*.sql; do case "$(basename "$f")" in 001-create.sql|002-add-isbn.sql) ;; *) rm "$f";; esac; done
OUT1=$(node migrate.js 2>&1) || { echo "Sur une base neuve, node migrate.js échoue : $OUT1"; exit 1; }
echo "$OUT1" | grep -q "Appliquée : 001-create.sql" || { echo "Sur une base neuve, 001-create.sql n'est pas appliquée. Sortie : $OUT1"; exit 1; }
echo "$OUT1" | grep -q "2 migration(s) appliquée(s)" || { echo "Sur une base neuve, on attend « 2 migration(s) appliquée(s). ». Sortie : $OUT1"; exit 1; }
OUT2=$(node migrate.js 2>&1)
echo "$OUT2" | grep -q "Base à jour" || { echo "Au second lancement, on attend « Base à jour, rien à appliquer. ». Sortie : $OUT2"; exit 1; }
node --input-type=module <<'JS' || exit 1
import { DatabaseSync } from "node:sqlite";
const db = new DatabaseSync("library.db");
const n = db.prepare("SELECT count(*) AS n FROM migrations").get().n;
if (n !== 2) { console.log(`La table migrations a ${n} ligne(s) : on en attend 2.`); process.exit(1); }
const isbn = db.prepare("SELECT isbn FROM books WHERE title = 'Dune'").get()?.isbn;
if (isbn !== "9782266320481") { console.log("Le livre Dune n'a pas son ISBN : 002-add-isbn.sql n'a pas été appliquée."); process.exit(1); }
JS
rm -rf "$T"
echo "migrate.js applique les deux migrations une fois, et une seule."
```

````solution
`migrate.js` :

```javascript
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

const MIGRATIONS_DIR = join(import.meta.dirname, "migrations");
const db = new DatabaseSync(join(import.meta.dirname, "library.db"));

// 1. La table qui note ce qui est appliqué
db.exec(`CREATE TABLE IF NOT EXISTS migrations (
  name TEXT PRIMARY KEY,
  applied_at TEXT NOT NULL
)`);

// 2. Les fichiers, dans l'ordre de leur numéro
const files = readdirSync(MIGRATIONS_DIR).filter((f) => f.endsWith(".sql")).sort();

// 3. Ce qui est déjà appliqué
const applied = new Set(db.prepare("SELECT name FROM migrations").all().map((row) => row.name));

// 4. Appliquer le reste, chacune dans une transaction
const record = db.prepare("INSERT INTO migrations (name, applied_at) VALUES (?, ?)");
let count = 0;
for (const name of files) {
  if (applied.has(name)) continue;
  const sql = readFileSync(join(MIGRATIONS_DIR, name), "utf8");
  db.exec("BEGIN");
  try {
    db.exec(sql);
    record.run(name, new Date().toISOString());
    db.exec("COMMIT");
  } catch (error) {
    db.exec("ROLLBACK");
    console.error(`Échec de ${name} : ${error.message}`);
    process.exit(1);
  }
  console.log(`Appliquée : ${name}`);
  count++;
}
console.log(count === 0 ? "Base à jour, rien à appliquer." : `${count} migration(s) appliquée(s).`);
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/node/migrations-lab/migrate.js <<'EOF'
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

const MIGRATIONS_DIR = join(import.meta.dirname, "migrations");
const db = new DatabaseSync(join(import.meta.dirname, "library.db"));

// 1. La table qui note ce qui est appliqué
db.exec(`CREATE TABLE IF NOT EXISTS migrations (
  name TEXT PRIMARY KEY,
  applied_at TEXT NOT NULL
)`);

// 2. Les fichiers, dans l'ordre de leur numéro
const files = readdirSync(MIGRATIONS_DIR).filter((f) => f.endsWith(".sql")).sort();

// 3. Ce qui est déjà appliqué
const applied = new Set(db.prepare("SELECT name FROM migrations").all().map((row) => row.name));

// 4. Appliquer le reste, chacune dans une transaction
const record = db.prepare("INSERT INTO migrations (name, applied_at) VALUES (?, ?)");
let count = 0;
for (const name of files) {
  if (applied.has(name)) continue;
  const sql = readFileSync(join(MIGRATIONS_DIR, name), "utf8");
  db.exec("BEGIN");
  try {
    db.exec(sql);
    record.run(name, new Date().toISOString());
    db.exec("COMMIT");
  } catch (error) {
    db.exec("ROLLBACK");
    console.error(`Échec de ${name} : ${error.message}`);
    process.exit(1);
  }
  console.log(`Appliquée : ${name}`);
  count++;
}
console.log(count === 0 ? "Base à jour, rien à appliquer." : `${count} migration(s) appliquée(s).`);
EOF
```
````

Lancez l'outil, **deux fois** de suite :

```exec
cd ~/byte-layers/node/migrations-lab && node migrate.js && node migrate.js
```

Le premier lancement crée `library.db` et affiche `Appliquée : 001-create.sql`, `Appliquée : 002-add-isbn.sql`, `2 migration(s) appliquée(s).` ; le second, `Base à jour, rien à appliquer.` : la table de suivi a noté les deux fichiers.

