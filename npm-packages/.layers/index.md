---
title: "npm : le projet, ses dépendances et ses scripts"
description: "Créer un projet avec npm init, lire package.json, installer un paquet avec npm install (node_modules, package-lock.json), distinguer dépendance et dépendance de développement, savoir ce qui se versionne, lancer les scripts avec npm run, essayer un outil avec npx, et situer pnpm et Yarn."
tags:
  - bit
  - nodejs
  - npm
difficulty: beginner
duration: 15
requires: "0.10.0"
contract:
  goal: "Créer un projet npm, installer une dépendance et lancer un script, en sachant ce qui se versionne et ce qui ne se versionne pas."
  level: beginner
  profile: [learner]
  knows: ["lancer un script avec node fichier.js", "les modules : import et export", "Git : ce qu'est un dépôt et un commit"]
  subject: ["npm", "package.json", "npm init", "npm install", "paquet", "registre npm", "node_modules", "package-lock.json", "dependencies, devDependencies", "version ^", ".gitignore", "scripts, npm run", "npx", "pnpm, Yarn"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

**npm** (*Node Package Manager*) est livré avec Node : il crée la fiche d'un projet, `package.json`, installe le code écrit par d'autres et lance les commandes du projet. Vous saurez créer un projet, installer une dépendance et savoir où elle va, distinguer ce qui se versionne de ce qui se reconstruit, lancer un script avec `npm run`, et essayer un outil avec `npx`.

**Prérequis** : lancer un script avec `node` ([L'environnement Node.js](https://byte-layers.com/fr/bits/node-environment)) et importer un module ([Les modules](https://byte-layers.com/fr/bits/node-modules)). Pour la partie « versionner », savoir ce qu'est un dépôt Git.

# npm : le projet, ses dépendances et ses scripts

Un programme a souvent besoin de ce que Node ne fournit pas : lire un CSV avec des guillemets, colorer un terminal, vérifier des types. Bien souvent, quelqu'un a déjà écrit ce code et l'a publié en **paquet** (*package*) : un dossier de code, avec son nom et sa version. npm va le chercher pour vous.

## `npm init` : la fiche du projet, `package.json`

Un dossier devient un projet npm quand il contient un fichier **`package.json`**. `npm init` le crée en posant des questions ; avec `-y`, il prend toutes les réponses par défaut.

```scene
lesson: assets/npm.scene.json
step: init
```

Voici ce qu'écrit `npm init -y` dans un dossier `biblio`, avec npm 11 (livré avec Node 24) :

```json
{
  "name": "biblio",
  "version": "1.0.0",
  "description": "",
  "main": "index.js",
  "scripts": {
    "test": "echo \"Error: no test specified\" && exit 1"
  },
  "keywords": [],
  "author": "",
  "license": "ISC",
  "type": "commonjs"
}
```

`name` et `version` identifient le projet ; `scripts` range ses commandes ; `"type"` dit comment Node lit les fichiers `.js` (voir [Les modules](https://byte-layers.com/fr/bits/node-modules)). Pour écrire avec `import`, passez-le à `"module"`, à la main ou avec `npm pkg set type=module`.

## `npm install` : télécharger un paquet dans `node_modules`

`npm install <nom>` demande le paquet au **registre npm** (le site npmjs.com), le copie dans le dossier **`node_modules`** du projet, et le note dans `package.json`.

```scene
lesson: assets/npm.scene.json
step: install
```

Trois choses ont changé dans le dossier. `package.json` a une rubrique `"dependencies": { "picocolors": "^1.1.1" }` : le **`^`** accepte les versions plus récentes tant que le premier chiffre ne change pas. Pour une version 0.x, il ne laisse passer que les correctifs : `^0.4.2` accepte `0.4.9`, pas `0.5.0`. `node_modules` contient le code du paquet, et de ses propres dépendances s'il en a. **`package-lock.json`** note la version exacte de chaque paquet installé : c'est lui qui garantit que tout le monde installe la même chose.

Le paquet s'importe ensuite par son nom, sans `./` : `import pc from "picocolors";`.

## Dépendance, ou dépendance de développement

Certains paquets servent au programme quand il tourne : ce sont les **`dependencies`**. D'autres ne servent qu'à ceux qui le développent : un vérificateur de types, un outil de test, un formateur. Ils s'installent avec **`--save-dev`** (ou `-D`) et vont dans **`devDependencies`** :

```bash
npm install --save-dev typescript
```

| Rubrique | Commande | Exemples |
|---|---|---|
| `dependencies` | `npm install <nom>` | une bibliothèque que votre code importe : `picocolors`, `express` |
| `devDependencies` | `npm install --save-dev <nom>` | un outil du développeur : `typescript`, un outil de test |

Lancé seul, `npm install` installe les deux rubriques : c'est la commande à taper après avoir récupéré un projet.

À vous : complétez la commande qui installe TypeScript comme outil du développeur, dans `devDependencies`.

```fill
place: stage
text: "npm install _____ typescript"
blanks:
  - answers: ["--save-dev", "-D"]
    hint: "L'option qui range le paquet avec les outils de développement : sa forme longue commence par --save."
```

## Ce qui se versionne, et ce qui se reconstruit

`node_modules` pèse vite des dizaines de mégaoctets, et il se reconstruit à l'identique à partir de deux fichiers. Il ne va donc **jamais** dans le dépôt Git.

```scene
lesson: assets/npm.scene.json
step: versionner
```

| Fichier | Dans le dépôt ? | Pourquoi |
|---|---|---|
| `package.json` | oui | la fiche du projet : dépendances et scripts |
| `package-lock.json` | oui | les versions exactes : tout le monde installe les mêmes |
| `node_modules/` | non, dans `.gitignore` | se reconstruit avec `npm install` ; lourd, et propre à chaque système |

Une ligne `node_modules/` dans le fichier `.gitignore` du projet suffit. Le lock ne se modifie jamais à la main : npm le réécrit à chaque installation.

## `npm run` : les commandes du projet

Les commandes d'un projet sont souvent longues, et toute l'équipe doit taper les mêmes. La rubrique **`scripts`** leur donne un nom court. `npm run <nom>` lance la commande qui porte ce nom.

```scene
lesson: assets/npm.scene.json
step: scripts
```

Trois détails à retenir :

- **Les arguments** : les mots tapés après le nom du script lui sont passés (`npm run convertir data/autre.csv`). Une option qui commence par un tiret, elle, serait prise par npm : on la met après **`--`** (`npm run convertir -- --verbose`).
- **Les raccourcis** : `test` et `start` se lancent sans `run` (`npm test`, `npm start`).
- **Les commandes des paquets** : dans un script, elles sont trouvées directement. `"check": "tsc --noEmit"` marche sans `npx`, parce que npm ajoute les commandes de `node_modules` au chemin de recherche.

À vous : complétez la commande qui lance le script `convertir` de `package.json`.

```fill
place: stage
text: "npm _____ convertir"
blanks:
  - answers: ["run"]
    hint: "Le mot anglais qui veut dire « lancer » ; seuls test et start s'en passent."
```

## `npx` : lancer un outil sans l'ajouter au projet

**`npx`** exécute la commande d'un paquet. Si le paquet est dans `node_modules`, il prend celui-là ; sinon, il le télécharge dans un cache, hors du projet.

```scene
lesson: assets/npm.scene.json
step: npx
```

On s'en sert pour un outil qu'on lance une fois (un générateur de projet : `npx @nestjs/cli new`), ou pour lancer à la main un outil installé dans le projet (`npx tsc`). Fixer la version (`npx cowsay@1.6.0`) évite qu'un tutoriel change de comportement le jour où l'outil évolue.

> 💡 **Remarque.** npm n'est pas le seul gestionnaire de paquets. **pnpm** partage les paquets entre projets sur le disque et installe plus vite ; **Yarn** a longtemps été plus rapide que npm et reste répandu. Tous lisent le même `package.json` et le même registre, chacun avec son propre fichier de verrouillage (`pnpm-lock.yaml`, `yarn.lock`) : un projet en choisit un seul.

> 📖 [`package.json` (doc npm)](https://docs.npmjs.com/cli/v11/configuring-npm/package-json) · [`npm install`](https://docs.npmjs.com/cli/v11/commands/npm-install) · [`package-lock.json`](https://docs.npmjs.com/cli/v11/configuring-npm/package-lock-json) · [`npm run`](https://docs.npmjs.com/cli/v11/commands/npm-run) · [`npx`](https://docs.npmjs.com/cli/v11/commands/npx)

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "npm"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Vous récupérez un projet Node depuis Git. Il contient `package.json` et `package-lock.json`, mais pas de `node_modules`. Que faites-vous ?"
    answers:
      - "Vous demandez à un collègue de vous envoyer son node_modules"
      - "Vous lancez npm install : npm reconstruit node_modules d'après le lock"
      - "Vous réinstallez chaque paquet un par un avec npm install <nom>"
    correct: 2
    explanation: "node_modules ne se versionne pas : il se reconstruit. npm install lit package.json et package-lock.json, et installe exactement les mêmes versions."
  - prompt: "Où va TypeScript installé avec `npm install --save-dev typescript` ?"
    answers:
      - "Dans dependencies : le programme en a besoin pour tourner"
      - "Dans devDependencies : c'est un outil pour ceux qui développent le projet"
      - "Nulle part : --save-dev l'installe sans le noter"
    correct: 2
    explanation: "--save-dev (ou -D) range le paquet dans devDependencies. Il est installé dans node_modules comme les autres, mais déclaré comme un outil de développement."
  - prompt: "`package.json` contient `\"scripts\": { \"todos\": \"node todos.js\" }`. Comment lancer `node todos.js 2` par npm ?"
    answers:
      - "npm todos 2"
      - "npm run todos -- 2"
      - "npx todos 2"
    correct: 2
    explanation: "npm run lance le script nommé, et lui passe les mots qui suivent ; le -- sépare clairement les arguments du script, et devient indispensable pour une option en tiret. Seuls test et start se passent de run."
```

## Récap

- **`npm init -y`** crée **`package.json`**, la fiche du projet ; `npm pkg set type=module` y règle les modules ES.
- **`npm install <nom>`** télécharge un paquet du **registre** dans **`node_modules`**, le note dans `dependencies`, et fige sa version dans **`package-lock.json`** ; `--save-dev` le range dans `devDependencies`.
- On versionne `package.json` et le lock, **jamais `node_modules`** (dans `.gitignore`) : `npm install` le reconstruit.
- **`npm run <nom>`** lance un script de `package.json`, avec ses arguments (après `--` pour une option qui commence par un tiret) ; **`npx`** lance l'outil d'un paquet, du projet ou d'un cache.

Pour lire et écrire des fichiers avec ce que Node fournit, sans paquet : [Lire et écrire des fichiers avec Node, et les chemins](https://byte-layers.com/fr/bits/node-fs-paths).

```ack
J'ai compris
```
