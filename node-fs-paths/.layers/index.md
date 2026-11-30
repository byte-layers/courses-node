---
title: "Lire et écrire des fichiers avec Node, et les chemins"
description: "Le module node:fs : readFileSync et l'encodage utf8, writeFileSync, existsSync et mkdirSync ; le piège du chemin relatif, qui part du dossier courant et pas du script ; import.meta.dirname et path.join pour un chemin qui marche d'où qu'on lance ; JSON.stringify et JSON.parse pour écrire et relire des données."
tags:
  - bit
  - nodejs
  - fichiers
difficulty: beginner
duration: 15
requires: "0.10.0"
contract:
  goal: "Lire et écrire des fichiers avec Node, avec des chemins qui ne dépendent pas du dossier d'où l'on lance le script."
  level: beginner
  profile: [learner]
  knows: ["lancer un script avec node fichier.js", "les modules : import et export", "JavaScript : chaînes, tableaux, objets", "le terminal : cd, dossier courant"]
  subject: ["node:fs", "readFileSync", "encodage utf8, Buffer", "writeFileSync", "existsSync, mkdirSync", "chemin relatif, chemin absolu", "dossier courant", "import.meta.dirname", "path.join", "ENOENT", "JSON.stringify, JSON.parse"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un script Node sert souvent à transformer des fichiers : lire un CSV, écrire un JSON. Le module **`node:fs`** (*file system*) s'en charge. Vous saurez lire un fichier en texte, écrire un fichier, relire du JSON, et surtout écrire un chemin qui marche **d'où qu'on lance le script**, avec `import.meta.dirname`.

**Prérequis** : lancer un script ([L'environnement Node.js](https://byte-layers.com/fr/bits/node-environment)) et importer un module intégré à Node ([Les modules](https://byte-layers.com/fr/bits/node-modules)). Les exemples sont des modules ES (`"type": "module"`).

# Lire et écrire des fichiers avec Node

Le navigateur n'a pas accès à vos fichiers, pour protéger votre disque des pages que vous visitez. Node, lui, tourne sur votre machine avec vos droits : il lit et écrit ce que vous pourriez lire et écrire vous-même.

## Lire un fichier : `readFileSync` et l'encodage `"utf8"`

**`readFileSync(chemin)`** lit tout le fichier et rend son contenu. Le projet de l'exemple contient `data/emprunts.csv`, trois lignes de texte :

```text
livre,lecteur,jours
Dune,Karim,21
Fondation,Léa,5
```

Que rend la lecture, sans puis avec un encodage ?

```scene
lesson: assets/fs-paths.scene.json
step: lire
```

Sans second argument, Node rend un **`Buffer`** : les octets du fichier, tels qu'ils sont sur le disque. Avec **`"utf8"`**, il les décode en texte, accents compris, et vous obtenez une chaîne qu'on découpe avec `split("\n")`. Pour un fichier texte, on donne donc toujours l'encodage.

## Le piège : un chemin relatif part du dossier courant

`"data/emprunts.csv"` est un chemin **relatif** : il ne dit pas où il commence. Node le complète avec le **dossier courant**, celui où se trouve le terminal (`process.cwd()`), et pas avec le dossier du script.

```scene
lesson: assets/fs-paths.scene.json
step: cwd
```

Le script n'a pas changé, mais lancé depuis votre dossier personnel `~`, il y cherche un dossier `data` qui n'existe pas, et s'arrête sur **`ENOENT`** (*Error NO ENTry* : pas de fichier à ce chemin). Ce piège arrive dès qu'on lance le script depuis un autre dossier : à la main, par une tâche planifiée, ou par npm. npm lance en effet ses scripts depuis le dossier de `package.json`, qui n'est pas toujours celui du script.

## `import.meta.dirname` et `path.join` : un chemin qui part du script

La solution : partir du dossier **du script**, que Node donne dans **`import.meta.dirname`**, et lui coller la suite avec **`path.join`** :

```javascript
import { readFileSync } from "node:fs";
import path from "node:path";

const chemin = path.join(import.meta.dirname, "data", "emprunts.csv");
console.log(readFileSync(chemin, "utf8"));
```

Que donne ce script lancé depuis votre dossier personnel, là où la version précédente échouait ?

```scene
lesson: assets/fs-paths.scene.json
step: dirname
```

| Morceau | Ce qu'il vaut, pour `/Users/lea/biblio/lire.js` |
|---|---|
| `import.meta.dirname` | `/Users/lea/biblio`, le dossier du fichier qui s'exécute |
| `import.meta.filename` | `/Users/lea/biblio/lire.js`, le fichier lui-même |
| `path.join(a, "data", "emprunts.csv")` | `/Users/lea/biblio/data/emprunts.csv`, avec `/` (ou `\` sous Windows) |

`import.meta.dirname` existe dans les modules ES depuis Node 20.11. En CommonJS, le même dossier s'appelle `__dirname` ; dans les anciens modules ES, on le calculait avec `fileURLToPath(import.meta.url)`, une ligne qu'on croise encore.

À vous : complétez la ligne pour que le chemin parte du dossier du script.

```fill
place: stage
text: "const chemin = path.join(import.meta._____, \"data\", \"emprunts.csv\");"
blanks:
  - answers: ["dirname"]
    hint: "Le nom du dossier, en anglais : directory name, en un mot."
```

## Écrire : `JSON.stringify`, puis `writeFileSync`

Pour garder un tableau d'objets après la fin du script, on l'écrit dans un fichier. **`writeFileSync(chemin, texte)`** écrit un texte : il crée le fichier, ou le **remplace entièrement** s'il existe. Le tableau se transforme donc d'abord en texte JSON avec **`JSON.stringify`**. Pour le relire, **`JSON.parse`** fait le chemin inverse.

```scene
lesson: assets/fs-paths.scene.json
step: ecrire
```

Les deux derniers arguments de `JSON.stringify(emprunts, null, 2)` indentent le texte de deux espaces : le fichier se relit à l'œil.

Avant d'écrire, il faut parfois s'assurer que le dossier existe : `writeFileSync` ne crée pas le dossier `data` s'il manque. Deux autres fonctions de `node:fs` servent à ça :

| Fonction | Ce qu'elle fait |
|---|---|
| `existsSync(chemin)` | rend `true` si le fichier ou le dossier existe |
| `mkdirSync(chemin, { recursive: true })` | crée le dossier, et ses parents s'ils manquent ; sans erreur s'il existe déjà |

> ⚠️ **`Sync` veut dire « attendre ».** Les fonctions qui finissent par `Sync` bloquent Node le temps de l'opération. Pour un script qui lit un fichier puis s'arrête, c'est le plus simple. Pour un serveur qui répond à plusieurs personnes, on préfère les versions asynchrones : voir [La boucle d'événements](https://byte-layers.com/fr/bits/node-async).

> 📖 [Le module `node:fs` (doc Node.js)](https://nodejs.org/docs/latest-v24.x/api/fs.html#fsreadfilesyncpath-options) · [`writeFileSync`](https://nodejs.org/docs/latest-v24.x/api/fs.html#fswritefilesyncfile-data-options) · [`path.join`](https://nodejs.org/docs/latest-v24.x/api/path.html#pathjoinpaths) · [`import.meta.dirname`](https://nodejs.org/docs/latest-v24.x/api/esm.html#importmetadirname)

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "Fichiers et chemins"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "`node lire.js` marche dans le dossier du projet, `biblio`, mais `node biblio/lire.js` lancé depuis le dossier parent affiche `ENOENT`. Le script lit `\"data/emprunts.csv\"`. Pourquoi ?"
    answers:
      - "Le fichier a été supprimé entre les deux lancements"
      - "Le chemin relatif part du dossier courant, et non du dossier du script"
      - "Node ne sait lire que des fichiers du dossier courant"
    correct: 2
    explanation: "Un chemin relatif est complété avec le dossier du terminal, pas celui du script : depuis le dossier parent, Node y cherche un sous-dossier data qui n'existe pas. path.join(import.meta.dirname, \"data\", \"emprunts.csv\") donne un chemin qui part du script."
  - prompt: "`console.log(readFileSync(\"notes.txt\"))` affiche `<Buffer 42 6f 6e …>`. Que manque-t-il ?"
    answers:
      - "L'encodage : readFileSync(\"notes.txt\", \"utf8\") rend du texte"
      - "Un await devant readFileSync"
      - "JSON.parse autour de l'appel"
    correct: 1
    explanation: "Sans encodage, readFileSync rend les octets bruts dans un Buffer. Avec \"utf8\", Node les décode en chaîne de caractères."
  - prompt: "Vous voulez enregistrer le tableau `emprunts` dans `emprunts.json`. Quelle ligne convient ?"
    answers:
      - "writeFileSync(\"emprunts.json\", emprunts);"
      - "writeFileSync(\"emprunts.json\", JSON.stringify(emprunts, null, 2));"
      - "writeFileSync(JSON.parse(emprunts));"
    correct: 2
    explanation: "writeFileSync écrit du texte : JSON.stringify transforme le tableau en texte JSON. JSON.parse fait l'inverse, à la relecture."
```

## Récap

- **`readFileSync(chemin, "utf8")`** lit un fichier en texte ; sans encodage, on obtient un **`Buffer`** d'octets.
- Un chemin **relatif** part du **dossier courant** (`process.cwd()`), pas du script : lancé d'ailleurs, il donne **`ENOENT`**.
- **`path.join(import.meta.dirname, …)`** construit un chemin qui part du dossier du script ; en CommonJS, c'est `__dirname`.
- **`writeFileSync`** crée ou remplace un fichier ; **`JSON.stringify`** fait le texte à écrire, **`JSON.parse`** refait les objets à la relecture.

Les fonctions `Sync` attendent la fin de l'opération ; pour comprendre ce que Node fait quand il n'attend pas : [La boucle d'événements : callback, promesse, async/await](https://byte-layers.com/fr/bits/node-async).

```ack
J'ai compris
```
