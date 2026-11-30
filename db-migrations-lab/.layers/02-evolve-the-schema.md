---
title: "02 - Faire évoluer le schéma"
description: "Écrire soi-même la migration 003, qui ajoute la date de retour des emprunts, et l'appliquer ; puis lancer une migration 004 qui échoue à mi-chemin, et constater que la transaction l'a annulée tout entière."
---

L'outil marche. Le schéma évolue maintenant comme il le fera dans un vrai projet : une migration de plus, puis une migration ratée. Les deux sections sont des **objectifs**.

## 02.1 - Ajouter la migration 003

<!-- goal: implement, run -->

La version 3 de l'application note le **retour** d'un livre : la table `loans` gagne une colonne `returned_at`, de type `TEXT`, vide tant que le livre n'est pas rendu.

🚧 **À écrire** : créez la migration `migrations/003-add-returned-at.sql`, qui ajoute cette colonne. Une seule instruction suffit.

📖 [`ALTER TABLE … ADD COLUMN` (SQLite)](https://www.sqlite.org/lang_altertable.html#alter_table_add_column)

```hint
Même forme que `002-add-isbn.sql` : `ALTER TABLE <table> ADD COLUMN <colonne> <type>;`.
```

Le contrôle suivant copie l'outil et les migrations dans un dossier temporaire, y applique tout sur une base neuve, et regarde les colonnes de `loans` :

```verify
D=~/byte-layers/node/migrations-lab
[ -f "$D/migrations/003-add-returned-at.sql" ] || { echo "Il n'y a pas de migrations/003-add-returned-at.sql."; exit 1; }
T=$(mktemp -d) && cp -R "$D/migrate.js" "$D/package.json" "$D/migrations" "$T/" && cd "$T" || exit 1
OUT=$(node migrate.js 2>&1) || { echo "Sur une base neuve, node migrate.js échoue : $OUT"; exit 1; }
echo "$OUT" | grep -q "Appliquée : 003-add-returned-at.sql" || { echo "003-add-returned-at.sql n'est pas appliquée. Sortie : $OUT"; exit 1; }
node --input-type=module <<'JS' || exit 1
import { DatabaseSync } from "node:sqlite";
const db = new DatabaseSync("library.db");
const cols = db.prepare("SELECT name FROM pragma_table_info('loans')").all().map((c) => c.name);
if (!cols.includes("returned_at")) { console.log(`Après 003, la table loans n'a pas de colonne returned_at (colonnes : ${cols.join(", ")}).`); process.exit(1); }
JS
rm -rf "$T"
echo "La migration 003 ajoute la colonne returned_at à loans."
```

````solution
`migrations/003-add-returned-at.sql` :

```sql
ALTER TABLE loans ADD COLUMN returned_at TEXT;
```

La même chose, écrite par une commande :

```bash
mkdir -p ~/byte-layers/node/migrations-lab/migrations && cat > ~/byte-layers/node/migrations-lab/migrations/003-add-returned-at.sql <<'EOF'
ALTER TABLE loans ADD COLUMN returned_at TEXT;
EOF
```
````

Lancez l'outil : il ne doit appliquer que le nouveau fichier.

```exec
cd ~/byte-layers/node/migrations-lab && node migrate.js
```

Seule la nouvelle migration s'applique : `Appliquée : 003-add-returned-at.sql`, puis `1 migration(s) appliquée(s).`. Sur la base d'un collègue restée en version 1, le même lancement appliquerait 002 puis 003, dans l'ordre.


## 02.2 - Une migration qui échoue à mi-chemin

<!-- goal: observe -->

🧪 **Expérience** : la migration `004-members.sql` crée une table des adhérents, puis y insère une ligne, avec une faute dans le nom de colonne (`nom` au lieu de `name`). La première instruction réussit, la seconde échoue :

```exec
cat > ~/byte-layers/node/migrations-lab/migrations/004-members.sql <<'EOF'
CREATE TABLE members (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL
);

INSERT INTO members (nom) VALUES ('Ada Lovelace');
EOF
```

Lancez l'outil, et affichez son code de sortie :

```exec
cd ~/byte-layers/node/migrations-lab && node migrate.js; echo "code de sortie : $?"
```

L'outil affiche `Échec de 004-members.sql : table members has no column named nom` et sort avec le code `1`. La question est ce qu'il reste du `CREATE TABLE members`, qui avait réussi. Regardez les tables de la base :

```exec
cd ~/byte-layers/node/migrations-lab && node -e 'const { DatabaseSync } = require("node:sqlite"); const db = new DatabaseSync("library.db"); console.log(db.prepare("SELECT name FROM sqlite_master WHERE type = ?").all("table").map((t) => t.name).join(", ")); console.log(db.prepare("SELECT name FROM migrations").all().map((m) => m.name).join(", "))'
```

La première ligne liste `migrations, books, loans` : **pas de `members`**. La seconde ne note que 001 à 003. Le `ROLLBACK` a défait tout le fichier, et la base est restée dans l'état de la version 3 : on corrige la migration et on relance, sans rien nettoyer à la main. Avec MySQL, ce ne serait pas vrai : il valide chaque `CREATE TABLE` aussitôt, même dans une transaction.

Cette migration n'a jamais été appliquée nulle part : on peut encore la supprimer. 🚧 **À faire** : retirez le fichier `migrations/004-members.sql` avant l'étape suivante.

```hint
Une seule commande, `rm`, avec le chemin du fichier dans le dossier `migrations`.
```

Le contrôle suivant vérifie que le fichier est parti, et que la base ne garde aucune trace de la migration ratée :

```verify
D=~/byte-layers/node/migrations-lab
[ -f "$D/migrations/004-members.sql" ] && { echo "migrations/004-members.sql est encore là : supprimez-la avec rm."; exit 1; }
cd "$D" && node --input-type=module <<'JS' || exit 1
import { DatabaseSync } from "node:sqlite";
const db = new DatabaseSync("library.db");
if (db.prepare("SELECT name FROM sqlite_master WHERE name = 'members'").get()) { console.log("La table members existe : la migration ratée n'a pas été annulée. Vérifiez le ROLLBACK de migrate.js."); process.exit(1); }
if (db.prepare("SELECT name FROM migrations WHERE name = '004-members.sql'").get()) { console.log("La table migrations note 004-members.sql alors qu'elle a échoué."); process.exit(1); }
JS
echo "La migration ratée a été annulée tout entière : ni table members, ni ligne dans migrations."
```

````solution
```bash
rm ~/byte-layers/node/migrations-lab/migrations/004-members.sql
```
````
