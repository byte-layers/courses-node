---
title: "03 - Provoquer une injection SQL, puis la corriger"
description: "Deux programmes collent la saisie dans le SQL : une recherche par titre et un ajout de livre. Les casser avec une apostrophe, leur faire lister les emprunteurs avec un UNION, effacer une table avec un DROP TABLE, puis les corriger avec une requête paramétrée dans le repository."
---

Les repositories écrits jusqu'ici n'utilisent que des `?` : ils sont sûrs. Cette étape montre ce qui arrive quand on s'en passe. Deux programmes vous sont donnés, écrits **comme il ne faut pas** : vous les attaquez, puis vous les corrigez. La première section **observe**, la seconde **corrige**.

## 03.1 - Attaquer une recherche et un ajout

<!-- goal: observe -->

`search.js` cherche les livres dont le titre contient un texte ; `add-book.js` ajoute un livre. Tous deux construisent leur SQL avec un gabarit de chaîne, `${…}`, et `add-book.js` le lance avec `db.exec`, qui accepte plusieurs instructions :

```exec
cat > ~/byte-layers/node/sqlite-lab/search.js <<'EOF'
import { db } from "./db.js";

const text = process.argv[2] ?? "";
const books = db.prepare(`SELECT id, title, author FROM books WHERE title LIKE '%${text}%'`).all();
for (const book of books) console.log(`${book.id}. ${book.title}, ${book.author}`);
console.log(`${books.length} livre(s) trouvé(s)`);
EOF
cat > ~/byte-layers/node/sqlite-lab/add-book.js <<'EOF'
import { db } from "./db.js";

const [title, author] = process.argv.slice(2);
db.exec(`INSERT INTO books (title, author) VALUES ('${title}', '${author}')`);
console.log(`Ajouté : ${title}`);
EOF
```

Essayez d'abord un usage normal, une recherche puis un ajout :

```exec
cd ~/byte-layers/node/sqlite-lab && node search.js dune && node add-book.js "Le Horla" "Guy de Maupassant"
```

La recherche trouve `1. Dune, Frank Herbert`, et l'ajout affiche `Ajouté : Le Horla`. 🧪 **Expérience 1** : un titre avec une **apostrophe**.

```exec
cd ~/byte-layers/node/sqlite-lab && node add-book.js "L'Étranger" "Albert Camus"; echo "code de sortie : $?"
```

Le programme s'arrête sur `Error: near "Étranger": syntax error`, code `ERR_SQLITE_ERROR`, et sort avec le code `1` : l'apostrophe de `L'Étranger` a fermé la chaîne SQL ouverte par le code. 🧪 **Expérience 2** : une recherche écrite pour lire **une autre table**.

```exec
cd ~/byte-layers/node/sqlite-lab && node search.js "' UNION SELECT id, borrower, loaned_at FROM loans --"
```

Après les livres, la liste affiche des lignes comme `1. Ada Lovelace, 2026-11-02` : les **emprunteurs** et leurs dates, sortis par une recherche de livres. Voici la requête que la base a reçue :

```text
SELECT id, title, author FROM books WHERE title LIKE '%' UNION SELECT id, borrower, loaned_at FROM loans --%'
```

Le `'` ferme la chaîne, l'`UNION` ajoute une seconde requête à trois colonnes, et `--` met la fin en commentaire.

🧪 **Expérience 3, à vous** : avec `add-book.js`, ajoutez un livre dont le « titre » ferme l'`INSERT`, puis enchaîne une seconde instruction, `DROP TABLE loans`, et met le reste en commentaire. `db.exec` lance toutes les instructions qu'il reçoit.

```hint
Le titre doit fermer la chaîne et la parenthèse de `VALUES ('…', '…')` : `Le Cid', 'Corneille'); DROP TABLE loans; --`. Passez-le entre guillemets doubles, suivi d'un auteur quelconque.
```

Le contrôle suivant regarde si la table `loans` existe encore dans `library.db` :

```verify
D=~/byte-layers/node/sqlite-lab
cd "$D" && node --input-type=module <<'JS' || exit 1
import { DatabaseSync } from "node:sqlite";
const db = new DatabaseSync("library.db");
const t = db.prepare("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'loans'").get();
if (t) { console.log("La table loans existe encore : l'injection n'a pas eu lieu. Le titre ferme-t-il bien la chaîne et la parenthèse ?"); process.exit(1); }
JS
echo "La table loans a été effacée par l'injection."
```

````solution
```bash
cd ~/byte-layers/node/sqlite-lab && node add-book.js "Le Cid', 'Corneille'); DROP TABLE loans; --" "?"
```
````

Le programme affiche `Ajouté : Le Cid', …` comme si tout allait bien. Lancez `app.js` : il échoue, la table des emprunts a disparu.

```exec
cd ~/byte-layers/node/sqlite-lab && node app.js; echo "code de sortie : $?"
```

L'erreur est `no such table: loans`. Remettez la base dans son état de départ : `schema.sql` recrée les deux tables et leurs données.

```exec
cd ~/byte-layers/node/sqlite-lab && node setup-db.js
```


## 03.2 - Corriger avec une requête paramétrée

<!-- goal: secure -->

Le remède n'est pas de nettoyer la saisie, mais de ne **jamais** la mettre dans le texte SQL : la requête garde un `?`, et la valeur part à part. La recherche rejoint le repository des livres, avec une nouvelle opération :

| Opération | Requête préparée | Ce qu'elle rend |
|---|---|---|
| `searchByTitle(text)` | une requête préparée qui cherche `text` dans les titres, triés par titre, sans jamais coller la saisie dans le SQL | les livres dont le titre contient `text` |

🚧 **À écrire** : trois fichiers.

1. Dans `book-repository.js`, préparez la requête ci-dessus et ajoutez l'opération `searchByTitle(text)`.
2. Réécrivez `search.js` pour qu'il appelle `bookRepository.searchByTitle(text)`, au lieu d'importer `db`.
3. Réécrivez `add-book.js` pour qu'il appelle `bookRepository.create({ title, author })`, et affiche `Ajouté : <titre> (n° <id>)`.

📖 [Les paramètres d'une requête préparée (`node:sqlite`)](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#binding-parameters) · [Se protéger de l'injection SQL (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)

```hint
La requête garde un `?` et ajoute les `%` **dans la base**, avec `||`, la concaténation de SQL : `SELECT id, title, author FROM books WHERE title LIKE '%' || ? || '%' ORDER BY title`. Dans le repository, `searchByTitle(text) { return selectByTitle.all(text); }`. Aucun des deux programmes ne doit plus contenir `${` dans du SQL, ni importer `db` : ils passent par `bookRepository`.
```

Le contrôle suivant remet la base à zéro, puis rejoue lui-même les trois attaques sur vos programmes :

```verify
D=~/byte-layers/node/sqlite-lab
grep -q "db.exec" "$D/add-book.js" && { echo "add-book.js lance encore db.exec : passez par bookRepository.create."; exit 1; }
grep -q '\${text}' "$D/search.js" && { echo "search.js colle encore la saisie dans le SQL : passez par bookRepository.searchByTitle."; exit 1; }
cd "$D" && node setup-db.js > /dev/null || exit 1
OUT=$(node search.js "' UNION SELECT id, borrower, loaned_at FROM loans --") || { echo "node search.js échoue sur la saisie piégée."; exit 1; }
echo "$OUT" | grep -q "Ada Lovelace" && { echo "La recherche piégée affiche encore les emprunteurs."; exit 1; }
echo "$OUT" | grep -q "^0 livre(s)" || { echo "La recherche piégée devrait trouver 0 livre(s) ; elle affiche : $OUT"; exit 1; }
node search.js fond | grep -q "Fondation" || { echo "La recherche normale « fond » ne trouve plus Fondation."; exit 1; }
node add-book.js "L'Étranger" "Albert Camus" > /dev/null || { echo "node add-book.js échoue sur L'Étranger."; exit 1; }
node add-book.js "Le Cid', 'Corneille'); DROP TABLE loans; --" "?" > /dev/null || { echo "node add-book.js échoue sur le titre piégé."; exit 1; }
node --input-type=module <<'JS' || exit 1
import { DatabaseSync } from "node:sqlite";
const db = new DatabaseSync("library.db");
if (!db.prepare("SELECT name FROM sqlite_master WHERE name = 'loans'").get()) { console.log("La table loans a disparu : l'injection passe encore."); process.exit(1); }
if (!db.prepare("SELECT id FROM books WHERE title = ?").get("Le Cid', 'Corneille'); DROP TABLE loans; --")) { console.log("Le titre piégé n'a pas été enregistré tel quel."); process.exit(1); }
if (!db.prepare("SELECT id FROM books WHERE title = ?").get("L'Étranger")) { console.log("L'Étranger n'a pas été ajouté."); process.exit(1); }
console.log("Les trois attaques échouent : la saisie reste une valeur.");
JS
```

````solution
`book-repository.js` :

```javascript
import { db } from "./db.js";

const selectAll = db.prepare("SELECT id, title, author FROM books ORDER BY title");
const selectById = db.prepare("SELECT id, title, author FROM books WHERE id = ?");
const insert = db.prepare("INSERT INTO books (title, author) VALUES (?, ?)");
const selectByTitle = db.prepare(
  "SELECT id, title, author FROM books WHERE title LIKE '%' || ? || '%' ORDER BY title",
);

export const bookRepository = {
  findAll() {
    return selectAll.all();
  },
  findById(id) {
    return selectById.get(id);
  },
  searchByTitle(text) {
    return selectByTitle.all(text);
  },
  create({ title, author }) {
    const { lastInsertRowid } = insert.run(title, author);
    return this.findById(lastInsertRowid);
  },
};
```

`search.js` :

```javascript
import { bookRepository } from "./book-repository.js";

const text = process.argv[2] ?? "";
const books = bookRepository.searchByTitle(text);
for (const book of books) console.log(`${book.id}. ${book.title}, ${book.author}`);
console.log(`${books.length} livre(s) trouvé(s)`);
```

`add-book.js` :

```javascript
import { bookRepository } from "./book-repository.js";

const [title, author] = process.argv.slice(2);
const book = bookRepository.create({ title, author });
console.log(`Ajouté : ${book.title} (n° ${book.id})`);
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/node/sqlite-lab/book-repository.js <<'EOF'
import { db } from "./db.js";

const selectAll = db.prepare("SELECT id, title, author FROM books ORDER BY title");
const selectById = db.prepare("SELECT id, title, author FROM books WHERE id = ?");
const insert = db.prepare("INSERT INTO books (title, author) VALUES (?, ?)");
const selectByTitle = db.prepare(
  "SELECT id, title, author FROM books WHERE title LIKE '%' || ? || '%' ORDER BY title",
);

export const bookRepository = {
  findAll() {
    return selectAll.all();
  },
  findById(id) {
    return selectById.get(id);
  },
  searchByTitle(text) {
    return selectByTitle.all(text);
  },
  create({ title, author }) {
    const { lastInsertRowid } = insert.run(title, author);
    return this.findById(lastInsertRowid);
  },
};
EOF
cat > ~/byte-layers/node/sqlite-lab/search.js <<'EOF'
import { bookRepository } from "./book-repository.js";

const text = process.argv[2] ?? "";
const books = bookRepository.searchByTitle(text);
for (const book of books) console.log(`${book.id}. ${book.title}, ${book.author}`);
console.log(`${books.length} livre(s) trouvé(s)`);
EOF
cat > ~/byte-layers/node/sqlite-lab/add-book.js <<'EOF'
import { bookRepository } from "./book-repository.js";

const [title, author] = process.argv.slice(2);
const book = bookRepository.create({ title, author });
console.log(`Ajouté : ${book.title} (n° ${book.id})`);
EOF
```
````

Rejouez les trois attaques sur le code corrigé :

```exec
cd ~/byte-layers/node/sqlite-lab && node add-book.js "L'Étranger" "Albert Camus" && node search.js "' UNION SELECT id, borrower, loaned_at FROM loans --" && node add-book.js "Le Cid', 'Corneille'); DROP TABLE loans; --" "?" && node app.js
```

`L'Étranger` s'ajoute ; la recherche piégée trouve `0 livre(s)`, puisqu'aucun titre ne contient ce texte ; le « titre » piégé est enregistré **tel quel**, apostrophes comprises ; et `app.js` liste toujours les emprunts.

> ⚖️ **Remarque.** Un `?` remplace une **valeur**, jamais un nom de colonne : pour un tri choisi par l'utilisateur, `ORDER BY ?` trie par une constante, sans erreur et sans trier. On vérifie alors le nom dans une **liste permise** écrite dans le code, comme le montre le bit [Requêtes paramétrées et injection SQL](https://byte-layers.com/fr/bits/sql-parameters).

## Récap

- Une connexion **ouverte dans chaque fonction** répète du code et paie l'ouverture à chaque appel : environ dix fois plus lent, ici, qu'une connexion partagée.
- Un module `db.js` est **évalué une fois** : tous les modules qui l'importent partagent la même connexion.
- Un **repository** par table range son SQL derrière des opérations nommées, avec des requêtes **préparées une fois**.
- Une saisie collée dans le SQL change la forme de la requête : une apostrophe la casse, un `UNION` lit une autre table, et avec `exec`, un `DROP TABLE` l'efface.
- Une **requête paramétrée** (`?`) envoie la valeur à part : elle ne devient jamais du SQL.

Pour la suite : faire évoluer ce schéma sans casser les bases existantes, dans [Un outil de migrations écrit à la main](https://byte-layers.com/fr/labs/db-migrations-lab).

## 🧹 Nettoyage

Tout le lab tient dans un dossier, base comprise. Pour le supprimer :

```exec
rm -rf ~/byte-layers/node/sqlite-lab
```
