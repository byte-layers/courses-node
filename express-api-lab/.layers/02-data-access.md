---
title: "02 - Écrire la couche d'accès aux données"
description: "Express ne fournit aucun accès aux données : écrire à la main un module repository qui range les emprunts dans un fichier JSON, avec findAll, findById, create, update et remove, et le tester sans serveur."
---

Express route les requêtes ; il ne sait rien de vos données. Où ranger les emprunts, comment les retrouver, qui choisit les identifiants : c'est à vous. Cette étape écrit cette **couche d'accès aux données** dans un seul module, `src/loans-repository.js`, qu'on appelle un **repository** : les routes de l'étape suivante l'appelleront sans savoir comment les emprunts sont stockés.

## 02.1 - Le repository des emprunts, sur un fichier JSON

<!-- goal: implement -->

Les emprunts sont rangés dans un fichier, `data/loans.json` : un tableau JSON. Chaque fonction du repository lit le fichier, travaille sur le tableau, et le réécrit s'il a changé. Le module exporte cinq fonctions, toutes `async` puisque lire et écrire un fichier prend du temps :

| Fonction | Reçoit | Rend |
|---|---|---|
| `findAll()` | rien | le tableau des emprunts |
| `findById(id)` | un identifiant, un **nombre** | l'emprunt, ou `undefined` s'il n'existe pas |
| `create(data)` | un emprunt sans `id` | l'emprunt créé, avec un `id` : le plus grand `id` existant plus un (1 pour le premier) |
| `update(id, data)` | un identifiant et un emprunt sans `id` | l'emprunt remplacé, ou `undefined` |
| `remove(id)` | un identifiant | `true` s'il a été supprimé, `false` s'il n'existait pas |

Le squelette vous donne la partie qui lit : `dataFile()`, le chemin du fichier (la variable d'environnement `LOANS_FILE` peut le changer, ce qui servira aux tests de l'étape 07), et `load()`, qui rend le tableau, vide si le fichier n'existe pas encore. Lisez-la : `save()` en est le symétrique.

🚧 **À écrire** : créez `src/loans-repository.js` avec le squelette suivant, et complétez les `TODO`.

```javascript
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';

function dataFile() {
  return process.env.LOANS_FILE ?? join(import.meta.dirname, '..', 'data', 'loans.json');
}

async function load() {
  try {
    return JSON.parse(await readFile(dataFile(), 'utf8'));
  } catch (err) {
    if (err.code === 'ENOENT') return [];
    throw err;
  }
}

async function save(loans) {
  // TODO : créer le dossier du fichier avec mkdir(dirname(…)),
  //        option { recursive: true }
  // TODO : écrire le tableau avec writeFile, en texte JSON indenté :
  //        JSON.stringify(loans, null, 2)
}

export async function findAll() {
  // TODO : rendre le tableau lu par load()
}

export async function findById(id) {
  // TODO : chercher l'emprunt dont loan.id vaut id, avec find
}

export async function create(data) {
  // TODO : calculer l'id : le plus grand id existant + 1, avec reduce
  //        et Math.max (0 au départ)
  // TODO : construire { id, ...data }, l'ajouter avec push,
  //        sauvegarder, puis le rendre
}

export async function update(id, data) {
  // TODO : trouver sa position avec findIndex ; -1 : rendre undefined
  // TODO : remplacer l'élément par { id, ...data }, sauvegarder, le rendre
}

export async function remove(id) {
  // TODO : garder les autres emprunts avec filter ; si rien n'a été
  //        retiré, rendre false ; sinon sauvegarder et rendre true
}
```

`import.meta.dirname` est le dossier du module lui-même (`src/`) : le fichier de données se trouve donc toujours à `data/loans.json` à la racine du projet, quel que soit le dossier d'où l'on lance Node. `ENOENT` est le code d'erreur de Node pour un fichier absent.

📖 [`fsPromises.writeFile`](https://nodejs.org/api/fs.html#fspromiseswritefilefile-data-options) · [`fsPromises.mkdir` et `recursive`](https://nodejs.org/api/fs.html#fspromisesmkdirpath-options) · [`Array.prototype.find`](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Array/find) · [`Array.prototype.reduce`](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Array/reduce) · [`Array.prototype.findIndex`](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Array/findIndex)

```hint
Chaque fonction commence par `const loans = await load();`. Pour l'identifiant : `loans.reduce((max, loan) => Math.max(max, loan.id), 0) + 1`. Pour `remove`, comparez la longueur du tableau filtré à celle de départ.
```

Le repository se teste **sans serveur** : un script peut l'importer et appeler ses fonctions. Le contrôle suivant le fait sur un fichier temporaire, sans toucher à `data/loans.json` : deux créations, une lecture, un remplacement, deux suppressions.

```verify
cd ~/byte-layers/node/loans-express 2>/dev/null || { echo "Le dossier ~/byte-layers/node/loans-express n'existe pas : faites l'étape 01."; exit 1; }
[ -f src/loans-repository.js ] || { echo "src/loans-repository.js n'existe pas encore."; exit 1; }
T=$(mktemp -d)
LOANS_FILE="$T/loans.json" node --input-type=module -e '
import * as repo from "./src/loans-repository.js";
const fail = (m) => { console.log(m); process.exit(1); };
for (const f of ["findAll", "findById", "create", "update", "remove"]) if (typeof repo[f] !== "function") fail(`Le module n exporte pas la fonction ${f}.`);
if ((await repo.findAll()).length !== 0) fail("findAll ne rend pas un tableau vide quand le fichier n existe pas.");
const a = await repo.create({ title: "Dune", borrower: "Karim", dueDate: "2026-12-15", returned: false });
const b = await repo.create({ title: "Fondation", borrower: "Léa", dueDate: "2026-12-20", returned: false });
if (a?.id !== 1 || b?.id !== 2) fail(`create rend les id ${a?.id} et ${b?.id} : on attend 1 puis 2.`);
if ((await repo.findById(2))?.title !== "Fondation") fail("findById(2) ne rend pas le second emprunt.");
if ((await repo.findById(9)) !== undefined) fail("findById(9) devrait rendre undefined.");
const u = await repo.update(1, { title: "Dune", borrower: "Karim", dueDate: "2026-12-15", returned: true });
if (u?.id !== 1 || u?.returned !== true) fail("update(1, …) ne rend pas l emprunt remplacé, avec son id.");
if ((await repo.update(9, {})) !== undefined) fail("update(9, …) devrait rendre undefined.");
if ((await repo.remove(2)) !== true || (await repo.remove(2)) !== false) fail("remove(2) doit rendre true, puis false la seconde fois.");
const all = await repo.findAll();
if (all.length !== 1 || all[0].returned !== true) fail("Après ces opérations, le fichier devrait contenir un seul emprunt, rendu : save écrit-il bien le tableau ?");
const c = await repo.create({ title: "Hypérion", borrower: "Inès", dueDate: "2026-12-01", returned: false });
if (c.id !== 2) fail(`Après suppression du 2, create rend l id ${c.id} : on attend le plus grand id + 1, soit 2.`);
console.log("Le repository crée, lit, remplace et supprime les emprunts dans le fichier.");
'
```

````solution
`src/loans-repository.js` :

```javascript
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';

function dataFile() {
  return process.env.LOANS_FILE ?? join(import.meta.dirname, '..', 'data', 'loans.json');
}

async function load() {
  try {
    return JSON.parse(await readFile(dataFile(), 'utf8'));
  } catch (err) {
    if (err.code === 'ENOENT') return [];
    throw err;
  }
}

async function save(loans) {
  await mkdir(dirname(dataFile()), { recursive: true });
  await writeFile(dataFile(), JSON.stringify(loans, null, 2));
}

export async function findAll() {
  return load();
}

export async function findById(id) {
  const loans = await load();
  return loans.find((loan) => loan.id === id);
}

export async function create(data) {
  const loans = await load();
  const id = loans.reduce((max, loan) => Math.max(max, loan.id), 0) + 1;
  const loan = { id, ...data };
  loans.push(loan);
  await save(loans);
  return loan;
}

export async function update(id, data) {
  const loans = await load();
  const index = loans.findIndex((loan) => loan.id === id);
  if (index === -1) return undefined;
  loans[index] = { id, ...data };
  await save(loans);
  return loans[index];
}

export async function remove(id) {
  const loans = await load();
  const kept = loans.filter((loan) => loan.id !== id);
  if (kept.length === loans.length) return false;
  await save(kept);
  return true;
}
```

Le fichier complet, écrit par une commande :

```bash
cd ~/byte-layers/node/loans-express
mkdir -p src
cat > src/loans-repository.js <<'EOF'
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';

function dataFile() {
  return process.env.LOANS_FILE ?? join(import.meta.dirname, '..', 'data', 'loans.json');
}

async function load() {
  try {
    return JSON.parse(await readFile(dataFile(), 'utf8'));
  } catch (err) {
    if (err.code === 'ENOENT') return [];
    throw err;
  }
}

async function save(loans) {
  await mkdir(dirname(dataFile()), { recursive: true });
  await writeFile(dataFile(), JSON.stringify(loans, null, 2));
}

export async function findAll() {
  return load();
}

export async function findById(id) {
  const loans = await load();
  return loans.find((loan) => loan.id === id);
}

export async function create(data) {
  const loans = await load();
  const id = loans.reduce((max, loan) => Math.max(max, loan.id), 0) + 1;
  const loan = { id, ...data };
  loans.push(loan);
  await save(loans);
  return loan;
}

export async function update(id, data) {
  const loans = await load();
  const index = loans.findIndex((loan) => loan.id === id);
  if (index === -1) return undefined;
  loans[index] = { id, ...data };
  await save(loans);
  return loans[index];
}

export async function remove(id) {
  const loans = await load();
  const kept = loans.filter((loan) => loan.id !== id);
  if (kept.length === loans.length) return false;
  await save(kept);
  return true;
}
EOF
```
````

> ⚖️ **Un fichier JSON comme base de données.** Ce stockage tient en quarante lignes et se lit à l'œil, mais chaque requête relit et réécrit tout le fichier, et deux écritures simultanées peuvent se perdre l'une l'autre. Une vraie API passe à une base de données ; le repository est justement là pour que ce changement ne touche que ce fichier. Le bit [Organiser l'accès aux données : connexion, pool, repository](https://byte-layers.com/fr/bits/data-access-layer) ouvre la stack qui remplace ce fichier par SQLite, puis par un ORM.
