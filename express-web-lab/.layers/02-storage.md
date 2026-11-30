---
title: "02 - Ranger les emprunts : fichier JSON ou SQLite"
description: "Écrire le module stockage.js, qui lit, retrouve et ajoute des emprunts, par l'un des deux chemins : un fichier JSON (chemin A, guidé) ou une base SQLite avec node:sqlite (chemin B). Les deux offrent les trois mêmes fonctions : le site ne verra pas la différence."
---

Les routes du site ne liront jamais un fichier ni une base elles-mêmes : elles appelleront un petit module, `stockage.js`, qui offre trois fonctions. Ce découpage a un avantage immédiat : vous pouvez ranger les emprunts **dans un fichier JSON** ou **dans une base SQLite**, et le reste du site reste le même.

| Fonction | Ce qu'elle rend |
|---|---|
| `lister()` | le tableau de tous les emprunts, chacun `{ id, livre, lecteur, retour }` |
| `trouver(id)` | l'emprunt de cet identifiant (un nombre), ou `undefined` s'il n'existe pas |
| `ajouter({ livre, lecteur, retour })` | enregistre un nouvel emprunt, lui donne un identifiant, et le rend |

Les trois fonctions sont **`async`** : elles rendent une promesse, que les routes attendront avec `await`. Lire un fichier est asynchrone, `node:sqlite` ne l'est pas, mais une même interface pour les deux évite de changer les routes le jour où l'on change de rangement.

**Choisissez un chemin** : le chemin A (fichier JSON) est guidé pas à pas ; le chemin B (SQLite) suppose que vous avez vu [SQLite avec node:sqlite](https://byte-layers.com/fr/bits/node-sqlite) et [Les requêtes paramétrées](https://byte-layers.com/fr/bits/sql-parameters). Faites l'un **ou** l'autre, dans la même section 02.2 : son contrôle accepte les deux rangements, et les étapes suivantes aussi.

## 02.1 - Les emprunts de départ

Trois emprunts pour commencer, dans `data/emprunts.json`. Le chemin A s'en sert comme fichier de données ; le chemin B peut l'ignorer, sa base se remplit seule.

```exec
mkdir -p ~/byte-layers/node/express-web/data && cat > ~/byte-layers/node/express-web/data/emprunts.json <<'EOF'
[
  { "id": 1, "livre": "Dune", "lecteur": "Karim", "retour": "2026-12-14" },
  { "id": 2, "livre": "Fondation", "lecteur": "Léa", "retour": "2026-12-03" },
  { "id": 3, "livre": "Les Fourmis", "lecteur": "Tomas", "retour": "2026-12-10" }
]
EOF
```

Les dates sont écrites `AAAA-MM-JJ`, le format que renvoie un champ `<input type="date">` : le formulaire de l'étape 04 les enverra ainsi.

## 02.2 - Écrire stockage.js : chemin A ou chemin B

<!-- goal: implement -->

Suivez **un seul** des deux chemins ci-dessous. Ils écrivent le même fichier, `stockage.js`, avec les mêmes trois fonctions ; le contrôle, en fin de section, accepte l'un comme l'autre.

**Chemin A : les emprunts dans un fichier JSON.**

🚧 **À écrire** : créez `~/byte-layers/node/express-web/stockage.js`, et écrivez-y les trois fonctions, exportées avec **`export async function`** :

- en tête, le chemin du fichier : `const FICHIER = join(import.meta.dirname, "data", "emprunts.json");`, avec `join` importé de `node:path` ;
- **`lister()`** lit le fichier avec `readFile` (de `node:fs/promises`) et rend `JSON.parse` du texte ;
- **`trouver(id)`** appelle `lister()` et rend l'emprunt dont `id` est égal, avec `find` ;
- **`ajouter({ livre, lecteur, retour })`** relit la liste, calcule l'identifiant suivant (le plus grand `id` plus 1 ; 1 si la liste est vide), ajoute l'emprunt, réécrit le fichier avec `writeFile` et `JSON.stringify(emprunts, null, 2) + "\n"`, et rend le nouvel emprunt.

📖 [fsPromises.readFile](https://nodejs.org/docs/latest-v24.x/api/fs.html#fspromisesreadfilepath-options) · [fsPromises.writeFile](https://nodejs.org/docs/latest-v24.x/api/fs.html#fspromiseswritefilefile-data-options) · [Array.prototype.find (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Array/find) · [Math.max (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Math/max).

```hint
L'identifiant suivant en une ligne : `Math.max(0, ...emprunts.map((e) => e.id)) + 1`. Le `0` sert de plancher quand la liste est vide (`Math.max()` sans argument vaut `-Infinity`).
```

**Chemin B : les emprunts dans une base SQLite.** Le chemin B range les emprunts dans une base **SQLite**, un fichier `emprunts.db` que le module **`node:sqlite`**, livré avec Node.js 24, lit et écrit sans rien installer.

🚧 **À écrire** : créez `~/byte-layers/node/express-web/stockage.js`, avec les mêmes trois fonctions `async` exportées qu'au chemin A :

- ouvrez la base avec **`new DatabaseSync(chemin)`** (de `node:sqlite`), le chemin étant `emprunts.db` à côté du module (`join(import.meta.dirname, "emprunts.db")`) ;
- créez la table si elle n'existe pas, avec **`db.exec`** : `emprunts`, avec `id INTEGER PRIMARY KEY` (SQLite lui donne seul une valeur) et trois colonnes `TEXT NOT NULL`, `livre`, `lecteur`, `retour` ;
- si la table est vide (`SELECT COUNT(*)`), insérez les trois emprunts de départ de 02.1 ;
- **`lister()`** rend `db.prepare("SELECT …").all()` ; **`trouver(id)`** rend `.get(id)` d'une requête avec `WHERE id = ?` ; **`ajouter`** fait un `INSERT … VALUES (?, ?, ?)` avec `.run(livre, lecteur, retour)` et rend l'emprunt avec `id: Number(resultat.lastInsertRowid)`.

Les valeurs passent toujours par des **`?`**, jamais collées dans le texte SQL : c'est ce qui empêche l'injection SQL.

📖 [new DatabaseSync](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#new-databasesyncpath-options) · [database.exec](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#databaseexecsql) · [database.prepare](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#databasepreparesql-options) · [statement.all](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#statementallnamedparameters-anonymousparameters) · [statement.get](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#statementgetnamedparameters-anonymousparameters) · [statement.run](https://nodejs.org/docs/latest-v24.x/api/sqlite.html#statementrunnamedparameters-anonymousparameters).

```hint
`.get()` rend `undefined` quand aucune ligne ne correspond : `trouver(9999)` n'a rien de particulier à faire. `lastInsertRowid` peut être un `BigInt` selon les réglages : `Number(…)` le ramène à un nombre ordinaire, comme les autres identifiants.
```

Le contrôle importe votre module, quel que soit le chemin pris, appelle les trois fonctions, puis remet les données dans leur état de départ :

```verify
D=~/byte-layers/node/express-web; cd "$D" || exit 1
[ -f stockage.js ] || { echo "Pas de stockage.js dans $D : écrivez-le (02.2, chemin A ou B)."; exit 1; }
for f in data/emprunts.json emprunts.db; do [ -f "$f" ] && cp "$f" "/tmp/bl-ew-$(basename "$f")"; done
restaurer() { for f in data/emprunts.json emprunts.db; do b="/tmp/bl-ew-$(basename "$f")"; if [ -f "$b" ]; then mv "$b" "$f"; else rm -f "$f"; fi; done; }
trap restaurer EXIT
node --input-type=module -e '
const s = await import(process.cwd() + "/stockage.js");
const fail = (m) => { console.log(m); process.exit(1); };
for (const f of ["lister", "trouver", "ajouter"]) if (typeof s[f] !== "function") fail(`stockage.js doit exporter la fonction ${f}.`);
const liste = await s.lister();
if (!Array.isArray(liste) || liste.length < 3) fail("lister() doit rendre le tableau des emprunts (au moins les trois de départ).");
const e = liste.find((x) => x.livre === "Fondation");
if (!e || typeof e.id !== "number" || e.lecteur !== "Léa" || e.retour !== "2026-12-03") fail("Chaque emprunt doit avoir id (un nombre), livre, lecteur et retour : Fondation, Léa, 2026-12-03 manque.");
const t = await s.trouver(e.id);
if (!t || t.livre !== "Fondation") fail(`trouver(${e.id}) doit rendre l’emprunt de Fondation.`);
if ((await s.trouver(9999)) !== undefined) fail("trouver(9999) doit rendre undefined : aucun emprunt n’a cet identifiant.");
const n = await s.ajouter({ livre: "Kindred", lecteur: "Contrôle", retour: "2026-12-31" });
if (!n || typeof n.id !== "number" || liste.some((x) => x.id === n.id)) fail("ajouter() doit rendre le nouvel emprunt, avec un identifiant neuf.");
const apres = await s.lister();
if (apres.length !== liste.length + 1 || !apres.some((x) => x.livre === "Kindred")) fail("Après ajouter(), lister() doit contenir le nouvel emprunt.");
if ((await s.trouver(n.id))?.livre !== "Kindred") fail("trouver() doit retrouver l’emprunt ajouté par son identifiant.");
console.log(`stockage.js marche : ${liste.length} emprunts, trouver, ajouter (identifiant ${n.id}).`);
'
```

````solution
`stockage.js` (chemin A) :

```javascript
// Chemin A : les emprunts dans un fichier JSON
import { readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";

const FICHIER = join(import.meta.dirname, "data", "emprunts.json");

export async function lister() {
  return JSON.parse(await readFile(FICHIER, "utf8"));
}

export async function trouver(id) {
  const emprunts = await lister();
  return emprunts.find((e) => e.id === id);
}

export async function ajouter({ livre, lecteur, retour }) {
  const emprunts = await lister();
  const id = Math.max(0, ...emprunts.map((e) => e.id)) + 1;
  const emprunt = { id, livre, lecteur, retour };
  emprunts.push(emprunt);
  await writeFile(FICHIER, JSON.stringify(emprunts, null, 2) + "\n");
  return emprunt;
}
```

Chemin A, le fichier écrit par une commande :

```bash
cat > ~/byte-layers/node/express-web/stockage.js <<'EOF'
// Chemin A : les emprunts dans un fichier JSON
import { readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";

const FICHIER = join(import.meta.dirname, "data", "emprunts.json");

export async function lister() {
  return JSON.parse(await readFile(FICHIER, "utf8"));
}

export async function trouver(id) {
  const emprunts = await lister();
  return emprunts.find((e) => e.id === id);
}

export async function ajouter({ livre, lecteur, retour }) {
  const emprunts = await lister();
  const id = Math.max(0, ...emprunts.map((e) => e.id)) + 1;
  const emprunt = { id, livre, lecteur, retour };
  emprunts.push(emprunt);
  await writeFile(FICHIER, JSON.stringify(emprunts, null, 2) + "\n");
  return emprunt;
}
EOF
```

`stockage.js` (chemin B) :

```javascript
// Chemin B : les emprunts dans une base SQLite, avec node:sqlite
import { DatabaseSync } from "node:sqlite";
import { join } from "node:path";

const db = new DatabaseSync(join(import.meta.dirname, "emprunts.db"));

db.exec(`CREATE TABLE IF NOT EXISTS emprunts (
  id INTEGER PRIMARY KEY,
  livre TEXT NOT NULL,
  lecteur TEXT NOT NULL,
  retour TEXT NOT NULL
)`);

// Une base neuve reçoit les trois emprunts de départ
if (db.prepare("SELECT COUNT(*) AS n FROM emprunts").get().n === 0) {
  const inserer = db.prepare("INSERT INTO emprunts (livre, lecteur, retour) VALUES (?, ?, ?)");
  inserer.run("Dune", "Karim", "2026-12-14");
  inserer.run("Fondation", "Léa", "2026-12-03");
  inserer.run("Les Fourmis", "Tomas", "2026-12-10");
}

export async function lister() {
  return db.prepare("SELECT id, livre, lecteur, retour FROM emprunts ORDER BY id").all();
}

export async function trouver(id) {
  return db.prepare("SELECT id, livre, lecteur, retour FROM emprunts WHERE id = ?").get(id);
}

export async function ajouter({ livre, lecteur, retour }) {
  const resultat = db
    .prepare("INSERT INTO emprunts (livre, lecteur, retour) VALUES (?, ?, ?)")
    .run(livre, lecteur, retour);
  return { id: Number(resultat.lastInsertRowid), livre, lecteur, retour };
}
```

Chemin B, le fichier écrit par une commande (elle remplace le `stockage.js` du chemin A : ne lancez que celle de votre chemin) :

```bash
cat > ~/byte-layers/node/express-web/stockage.js <<'EOF'
// Chemin B : les emprunts dans une base SQLite, avec node:sqlite
import { DatabaseSync } from "node:sqlite";
import { join } from "node:path";

const db = new DatabaseSync(join(import.meta.dirname, "emprunts.db"));

db.exec(`CREATE TABLE IF NOT EXISTS emprunts (
  id INTEGER PRIMARY KEY,
  livre TEXT NOT NULL,
  lecteur TEXT NOT NULL,
  retour TEXT NOT NULL
)`);

// Une base neuve reçoit les trois emprunts de départ
if (db.prepare("SELECT COUNT(*) AS n FROM emprunts").get().n === 0) {
  const inserer = db.prepare("INSERT INTO emprunts (livre, lecteur, retour) VALUES (?, ?, ?)");
  inserer.run("Dune", "Karim", "2026-12-14");
  inserer.run("Fondation", "Léa", "2026-12-03");
  inserer.run("Les Fourmis", "Tomas", "2026-12-10");
}

export async function lister() {
  return db.prepare("SELECT id, livre, lecteur, retour FROM emprunts ORDER BY id").all();
}

export async function trouver(id) {
  return db.prepare("SELECT id, livre, lecteur, retour FROM emprunts WHERE id = ?").get(id);
}

export async function ajouter({ livre, lecteur, retour }) {
  const resultat = db
    .prepare("INSERT INTO emprunts (livre, lecteur, retour) VALUES (?, ?, ?)")
    .run(livre, lecteur, retour);
  return { id: Number(resultat.lastInsertRowid), livre, lecteur, retour };
}
EOF
```
````

> ⚖️ **Fichier JSON ou base ?** Le fichier se lit d'un coup d'œil et ne demande rien, mais chaque ajout relit et réécrit tout le fichier, et deux ajouts au même instant peuvent s'écraser : l'un des deux est perdu. Une base comme SQLite écrit une ligne à la fois, et garantit qu'une écriture est faite entière ou pas du tout. Pour un site de quartier, le fichier suffit ; dès que plusieurs personnes écrivent en même temps, la base s'impose.
