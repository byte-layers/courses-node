---
title: "03 - Modifier une migration passée"
description: "Ajouter un index en modifiant 002-add-isbn.sql, déjà appliquée : l'outil répond « Base à jour », et une base neuve n'a pas le même schéma que l'ancienne. Puis ajouter une empreinte SHA-256 à la table de suivi, qui refuse le fichier modifié, et faire la modification comme il faut, dans une nouvelle migration."
---

Une migration appliquée ne se modifie plus. Cette étape montre pourquoi, puis donne à l'outil le moyen de le repérer, et fait la modification comme il faut. La première section **observe** ; les deux suivantes **écrivent**, la seconde moins guidée.

## 03.1 - Modifier 002, et voir les bases diverger

<!-- goal: observe -->

La recherche par titre devient lente, il faut un **index** sur `books.title`. 🧪 **Expérience** : au lieu d'écrire une migration 004, vous ajoutez la ligne à `002-add-isbn.sql`, déjà appliquée :

```exec
cd ~/byte-layers/node/migrations-lab && echo 'CREATE INDEX books_title ON books (title);' >> migrations/002-add-isbn.sql && node migrate.js
```

L'outil répond `Base à jour, rien à appliquer.` : la table de suivi note `002-add-isbn.sql`, et il ne regarde que le **nom**. Votre base n'a pas l'index. Un collègue qui arrive dans le projet part, lui, d'une base neuve. Simulez-le avec une copie du projet, sans `library.db` :

```exec
mkdir -p ~/byte-layers/node/migrations-lab-new && cp -R ~/byte-layers/node/migrations-lab/migrate.js ~/byte-layers/node/migrations-lab/package.json ~/byte-layers/node/migrations-lab/migrations ~/byte-layers/node/migrations-lab-new/ && cd ~/byte-layers/node/migrations-lab-new && node migrate.js
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `mkdir -p …/migrations-lab-new` | crée le dossier du « collègue » |
> | `cp -R … migrate.js … package.json … migrations …-new/` | y copie l'outil, le `package.json` et le dossier des migrations, mais pas la base |
> | `cd …-new && node migrate.js` | lance l'outil dans la copie : il crée une base neuve et y applique tout |

La copie applique les trois migrations, avec la 002 modifiée. Comparez les index des deux bases :

```exec
for d in migrations-lab migrations-lab-new; do cd ~/byte-layers/node/$d && node -e 'const { DatabaseSync } = require("node:sqlite"); const db = new DatabaseSync("library.db"); const idx = db.prepare("SELECT name FROM sqlite_master WHERE type = ? AND tbl_name = ?").all("index", "books"); console.log(process.argv[1], ":", idx.map((i) => i.name).join(", ") || "aucun index")' "$d"; done
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `for d in migrations-lab migrations-lab-new; do … done` | répète la commande pour les deux dossiers, `$d` valant l'un puis l'autre |
> | `node -e '…' "$d"` | lance un petit script qui ouvre `library.db` du dossier courant et liste les index de la table `books` ; `"$d"` lui est passé en argument, pour l'affichage |

`migrations-lab : aucun index`, `migrations-lab-new : books_title`. Les deux bases ont **la même table de suivi** et **pas le même schéma**, et rien ne le signale. En production, une requête rapide chez le collègue serait lente sur le serveur, sans que personne ne sache pourquoi.

```acknowledge
J'ai vu les deux bases diverger
```


## 03.2 - Une empreinte qui refuse le fichier modifié

<!-- goal: implement, run -->

Flyway et Liquibase repèrent ce cas : leur table de suivi note une **empreinte** (*checksum*) du contenu de chaque fichier. Vous ajoutez la même chose à `migrate.js`. Cette partie est **moins guidée** : le tableau dit ce qu'il faut obtenir, l'indice dit comment.

| Changement | Ce qu'il fait |
|---|---|
| une colonne `checksum TEXT NOT NULL` | la table `migrations` note l'empreinte de chaque fichier appliqué |
| une empreinte SHA-256 du contenu, avec le module `node:crypto` | calcule l'empreinte de chaque fichier lu |
| un contrôle **avant** d'appliquer | pour chaque fichier déjà noté, si l'empreinte a changé : `<nom> a été modifiée après avoir été appliquée.`, puis `Remettez le fichier tel qu'il était, et écrivez la modification dans une nouvelle migration.`, et une sortie en code `1`, sans rien appliquer |

🚧 **À écrire** : modifiez `migrate.js` en ce sens. Lisez d'abord chaque fichier avec son empreinte, faites le contrôle, puis appliquez le reste en notant l'empreinte avec le nom.

📖 [`crypto.createHash`](https://nodejs.org/docs/latest-v24.x/api/crypto.html#cryptocreatehashalgorithm-options) · [Les migrations versionnées et leur checksum (Flyway)](https://documentation.red-gate.com/flyway/flyway-concepts/migrations/versioned-migrations)

```hint
L'empreinte : `createHash("sha256").update(sql).digest("hex")`. Construisez d'abord un tableau `migrations` de `{ name, sql, checksum }`. Le `Set` des noms devient une `Map` du nom vers l'empreinte notée : `new Map(db.prepare("SELECT name, checksum FROM migrations").all().map((row) => [row.name, row.checksum]))`. Le contrôle : `const noted = applied.get(m.name); if (noted && noted !== m.checksum) { … process.exit(1); }`.
```

Le contrôle suivant copie votre outil et vos migrations dans un dossier temporaire, les applique sur une base neuve, modifie 002, puis relance l'outil, qui doit refuser :

```verify
D=~/byte-layers/node/migrations-lab
grep -q "createHash" "$D/migrate.js" || { echo "migrate.js ne calcule pas d'empreinte : utilisez createHash de node:crypto."; exit 1; }
T=$(mktemp -d) && cp -R "$D/migrate.js" "$D/package.json" "$D/migrations" "$T/" && cd "$T" || exit 1
node migrate.js > /dev/null 2>&1 || { echo "Sur une base neuve, node migrate.js échoue."; exit 1; }
echo "-- modifiée" >> migrations/002-add-isbn.sql
OUT=$(node migrate.js 2>&1); RC=$?
[ "$RC" = "1" ] || { echo "Avec 002 modifiée, migrate.js sort avec le code $RC : on attend 1. Sortie : $OUT"; exit 1; }
echo "$OUT" | grep -q "002-add-isbn.sql a été modifiée" || { echo "Avec 002 modifiée, on attend « 002-add-isbn.sql a été modifiée après avoir été appliquée. ». Sortie : $OUT"; exit 1; }
rm -rf "$T"
echo "L'empreinte refuse une migration modifiée après son application."
```

````solution
`migrate.js` :

```javascript
import { createHash } from "node:crypto";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

const MIGRATIONS_DIR = join(import.meta.dirname, "migrations");
const db = new DatabaseSync(join(import.meta.dirname, "library.db"));

// 1. La table qui note ce qui est appliqué, avec l'empreinte de chaque fichier
db.exec(`CREATE TABLE IF NOT EXISTS migrations (
  name TEXT PRIMARY KEY,
  checksum TEXT NOT NULL,
  applied_at TEXT NOT NULL
)`);

// 2. Les fichiers, dans l'ordre de leur numéro, avec leur contenu et leur empreinte
const files = readdirSync(MIGRATIONS_DIR).filter((f) => f.endsWith(".sql")).sort();
const migrations = files.map((name) => {
  const sql = readFileSync(join(MIGRATIONS_DIR, name), "utf8");
  return { name, sql, checksum: createHash("sha256").update(sql).digest("hex") };
});

// 3. Ce qui est déjà appliqué : le nom et l'empreinte notés
const applied = new Map(
  db.prepare("SELECT name, checksum FROM migrations").all().map((row) => [row.name, row.checksum]),
);

// 4. Une migration déjà appliquée ne doit pas avoir changé
for (const migration of migrations) {
  const noted = applied.get(migration.name);
  if (noted && noted !== migration.checksum) {
    console.error(`${migration.name} a été modifiée après avoir été appliquée.`);
    console.error("Remettez le fichier tel qu'il était, et écrivez la modification dans une nouvelle migration.");
    process.exit(1);
  }
}

// 5. Appliquer le reste, chacune dans une transaction
const record = db.prepare("INSERT INTO migrations (name, checksum, applied_at) VALUES (?, ?, ?)");
let count = 0;
for (const migration of migrations) {
  if (applied.has(migration.name)) continue;
  db.exec("BEGIN");
  try {
    db.exec(migration.sql);
    record.run(migration.name, migration.checksum, new Date().toISOString());
    db.exec("COMMIT");
  } catch (error) {
    db.exec("ROLLBACK");
    console.error(`Échec de ${migration.name} : ${error.message}`);
    process.exit(1);
  }
  console.log(`Appliquée : ${migration.name}`);
  count++;
}
console.log(count === 0 ? "Base à jour, rien à appliquer." : `${count} migration(s) appliquée(s).`);
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/node/migrations-lab/migrate.js <<'EOF'
import { createHash } from "node:crypto";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

const MIGRATIONS_DIR = join(import.meta.dirname, "migrations");
const db = new DatabaseSync(join(import.meta.dirname, "library.db"));

// 1. La table qui note ce qui est appliqué, avec l'empreinte de chaque fichier
db.exec(`CREATE TABLE IF NOT EXISTS migrations (
  name TEXT PRIMARY KEY,
  checksum TEXT NOT NULL,
  applied_at TEXT NOT NULL
)`);

// 2. Les fichiers, dans l'ordre de leur numéro, avec leur contenu et leur empreinte
const files = readdirSync(MIGRATIONS_DIR).filter((f) => f.endsWith(".sql")).sort();
const migrations = files.map((name) => {
  const sql = readFileSync(join(MIGRATIONS_DIR, name), "utf8");
  return { name, sql, checksum: createHash("sha256").update(sql).digest("hex") };
});

// 3. Ce qui est déjà appliqué : le nom et l'empreinte notés
const applied = new Map(
  db.prepare("SELECT name, checksum FROM migrations").all().map((row) => [row.name, row.checksum]),
);

// 4. Une migration déjà appliquée ne doit pas avoir changé
for (const migration of migrations) {
  const noted = applied.get(migration.name);
  if (noted && noted !== migration.checksum) {
    console.error(`${migration.name} a été modifiée après avoir été appliquée.`);
    console.error("Remettez le fichier tel qu'il était, et écrivez la modification dans une nouvelle migration.");
    process.exit(1);
  }
}

// 5. Appliquer le reste, chacune dans une transaction
const record = db.prepare("INSERT INTO migrations (name, checksum, applied_at) VALUES (?, ?, ?)");
let count = 0;
for (const migration of migrations) {
  if (applied.has(migration.name)) continue;
  db.exec("BEGIN");
  try {
    db.exec(migration.sql);
    record.run(migration.name, migration.checksum, new Date().toISOString());
    db.exec("COMMIT");
  } catch (error) {
    db.exec("ROLLBACK");
    console.error(`Échec de ${migration.name} : ${error.message}`);
    process.exit(1);
  }
  console.log(`Appliquée : ${migration.name}`);
  count++;
}
console.log(count === 0 ? "Base à jour, rien à appliquer." : `${count} migration(s) appliquée(s).`);
EOF
```
````

La table `migrations` de votre base n'a pas de colonne `checksum` : `CREATE TABLE IF NOT EXISTS` ne la modifie pas. Sur ce poste d'exercice, le plus simple est de repartir d'une base neuve. Remettez aussi `002-add-isbn.sql` tel qu'il était, sans la ligne de l'index :

```exec
cd ~/byte-layers/node/migrations-lab && rm library.db && sed -i.bak '/books_title/d' migrations/002-add-isbn.sql && rm migrations/002-add-isbn.sql.bak && node migrate.js
```

Les trois migrations s'appliquent, avec leur empreinte. 🧪 Refaites maintenant la modification interdite, et affichez le code de sortie :

```exec
cd ~/byte-layers/node/migrations-lab && echo 'CREATE INDEX books_title ON books (title);' >> migrations/002-add-isbn.sql && node migrate.js; echo "code de sortie : $?"
```

Cette fois, l'outil refuse : `002-add-isbn.sql a été modifiée après avoir été appliquée.`, et le code de sortie est `1`.

## 03.3 - Faire la modification comme il faut

<!-- goal: implement, run -->

Faites ce que demande l'outil. 🚧 **À écrire** : remettez `migrations/002-add-isbn.sql` tel qu'il était, sans la ligne de l'index, puis écrivez l'index dans une **nouvelle** migration, `migrations/004-index-title.sql`.

📖 [`CREATE INDEX` (SQLite)](https://www.sqlite.org/lang_createindex.html)

```hint
Pour 002, retirez la dernière ligne dans votre éditeur, ou avec `sed -i.bak '/books_title/d' …` (puis supprimez le `.bak`). La migration 004 tient en une ligne : la même instruction `CREATE INDEX` que celle retirée de 002.
```

Le contrôle suivant vérifie les deux fichiers, puis lance votre outil sur une copie de votre base, qui doit appliquer 004 sans refus :

```verify
D=~/byte-layers/node/migrations-lab
grep -q "books_title" "$D/migrations/002-add-isbn.sql" && { echo "002-add-isbn.sql contient encore l'index : remettez-le tel qu'il était."; exit 1; }
[ -f "$D/migrations/004-index-title.sql" ] || { echo "Il n'y a pas de migrations/004-index-title.sql."; exit 1; }
T=$(mktemp -d) && cp -R "$D/migrate.js" "$D/package.json" "$D/migrations" "$D/library.db" "$T/" && cd "$T" || exit 1
OUT=$(node migrate.js 2>&1) || { echo "Sur une copie de votre base, l'outil refuse ou échoue : $OUT"; exit 1; }
echo "$OUT" | grep -q "Appliquée : 004-index-title.sql" || { echo "004-index-title.sql n'est pas appliquée. Sortie : $OUT"; exit 1; }
node -e 'const { DatabaseSync } = require("node:sqlite"); process.exit(new DatabaseSync("library.db").prepare("SELECT name FROM sqlite_master WHERE type = ? AND tbl_name = ?").get("index", "books") ? 0 : 1)' || { echo "Après 004, la table books n'a pas d'index."; exit 1; }
rm -rf "$T"
echo "002 est revenue à son état, et l'index arrive par la migration 004."
```

````solution
`migrations/004-index-title.sql` :

```sql
CREATE INDEX books_title ON books (title);
```

La même chose, écrite par une commande, avec le retour de 002 :

```bash
cd ~/byte-layers/node/migrations-lab && sed -i.bak '/books_title/d' migrations/002-add-isbn.sql && rm migrations/002-add-isbn.sql.bak && echo 'CREATE INDEX books_title ON books (title);' > migrations/004-index-title.sql
```
````

Lancez maintenant l'outil sur votre vraie base : il ne doit appliquer que la migration 004.

```exec
cd ~/byte-layers/node/migrations-lab && node migrate.js
```

`Appliquée : 004-index-title.sql` : votre base a l'index, et celle de n'importe quel collègue l'aura au prochain `node migrate.js`, sans base neuve.

> ⚖️ **Remarque.** Knex et TypeORM ne notent que le **nom** des migrations, comme la première version de votre outil : avec eux, la règle « ne jamais modifier » ne repose que sur l'équipe et la relecture du code. Flyway et Liquibase, eux, notent une empreinte et refusent, comme la seconde.

## Récap

- Une **migration** est un fichier SQL numéroté ; l'outil applique, **dans l'ordre**, ceux que la **table de suivi** n'a pas encore notés.
- Chaque migration passe dans une **transaction** : une migration ratée ne laisse rien derrière elle, ni changement, ni ligne de suivi.
- Modifier une migration déjà appliquée ne change que les **bases neuves** : les bases divergent sans que rien ne le dise.
- Une **empreinte** du contenu de chaque fichier, notée à l'application, détecte la modification ; la bonne correction est une **nouvelle** migration.

Pour la suite : les migrations de Knex et de TypeORM, et le même repository écrit avec chacun, dans [Le même repository avec Knex puis TypeORM](https://byte-layers.com/fr/labs/knex-typeorm-lab).

## 🧹 Nettoyage

Le lab tient dans deux dossiers : le vôtre, et la copie du « collègue ». Pour les supprimer :

```exec
rm -rf ~/byte-layers/node/migrations-lab ~/byte-layers/node/migrations-lab-new
```
