---
title: "Les modules : import, export, et le CommonJS qu'on croise encore"
description: "Découper un programme Node en fichiers : export et import des modules ES, le champ type de package.json et l'erreur Cannot use import statement outside a module, les extensions .mjs et .cjs, le CommonJS (require, module.exports) qu'on rencontre encore, et les modules intégrés à Node avec le préfixe node:."
tags:
  - bit
  - nodejs
  - javascript
  - modules
difficulty: beginner
duration: 15
requires: "0.10.0"
contract:
  goal: "Découper un programme en modules avec import et export, et reconnaître le CommonJS qu'on rencontre encore."
  level: beginner
  profile: [learner]
  knows: ["JavaScript : fonctions et objets", "lancer un script avec node fichier.js"]
  subject: ["module", "export", "import", "export par défaut, export nommé", "modules ES", "CommonJS", "require", "module.exports", "champ type de package.json", ".mjs, .cjs", "modules intégrés node:"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un programme qui grandit se découpe en fichiers, les **modules** : chacun range quelques fonctions et les partage avec les autres. Vous saurez exporter et importer avec `export` et `import`, régler le champ `"type"` qui fait marcher ou casser `import`, reconnaître le **CommonJS** (`require`, `module.exports`) qu'on trouve encore dans beaucoup de projets, et importer les modules livrés avec Node.

**Prérequis** : lancer un script avec `node`, vu au bit [L'environnement Node.js](https://byte-layers.com/fr/bits/node-environment). Le fichier `package.json` est expliqué en détail au bit [npm : le projet, ses dépendances et ses scripts](https://byte-layers.com/fr/bits/npm-packages) ; ici, seul son champ `"type"` compte.

# Découper un programme en modules

## Pourquoi des modules

Une application, et même un script un peu long, tient rarement dans un seul fichier. Et une fonction utile à plusieurs fichiers, on veut l'écrire **une fois** et la **réutiliser**. Dans le navigateur, c'est la page HTML qui charge les scripts, avec ses balises `<script>`. Hors du navigateur, il n'y a pas de page : il a fallu une syntaxe pour qu'un fichier JavaScript en charge un autre.

```scene
lesson: assets/modules-2d.scene.json
step: why
```

Chaque fichier devient ainsi un **module**. Ce qu'il déclare reste **privé**, sauf ce qu'il **exporte**, qui devient **public**. Ses exports forment son **API** : les fonctions que les autres fichiers peuvent appeler. C'est une API de code, pas une API web.

## Deux systèmes : les modules ES et le CommonJS

JavaScript a deux systèmes de modules. Les **modules ES** (`export`, `import`) sont le standard du langage, le même que dans le navigateur. Le **CommonJS** (`module.exports`, `require`) est le système que Node avait avant eux ; on le croise encore dans beaucoup de projets, d'exemples en ligne et de bibliothèques. Voici le même découpage dans les deux.

```scene
lesson: assets/modules-2d.scene.json
step: systems
```

| | Modules ES | CommonJS |
|---|---|---|
| exporter | `export function ajouter…` | `module.exports = { ajouter }` |
| importer | `import { ajouter } from "./calc.js"` | `const { ajouter } = require("./calc.cjs")` |
| dossier du fichier | `import.meta.dirname` | `__dirname` |

Pour du code neuf, on écrit des modules ES. Le CommonJS, il faut savoir le lire.

## Le chemin d'un module : `./` et l'extension

Avec Node, le chemin d'un de vos fichiers part du fichier qui importe : `./` pour le même dossier, `../` pour le dossier parent (`"../outils/calc.js"`). Sans l'un des deux, Node cherche un **paquet** installé de ce nom : `"calc.js"` donne `Cannot find package 'calc.js'`. Dans un module ES, le chemin **garde aussi son extension** : `"./calc"` donne `Cannot find module`.

Vous verrez pourtant souvent des chemins sans extension. En CommonJS, `require("./calc")` essaie `calc.js` de lui-même. Et un **outil de build** (Vite, webpack…), ou TypeScript réglé pour l'un d'eux, cherche lui-même le bon fichier, `.ts` ou `.js` : c'est alors l'outil qui complète le chemin, pas Node.

À vous, avec les deux fichiers l'un sous l'autre : faites partager la fonction `ajouter` par `calc.js`, puis complétez le chemin pour que `index.js` la charge.

```fill
place: stage
file: assets/modules-es.fill.js
solution: assets/modules-es.js
blanks:
  - answers: ["export"]
    case: exact
    hint: "Le mot qui rend la fonction visible des autres fichiers, devant function."
  - answers: ["./calc.js"]
    hint: "calc.js est dans le même dossier : le chemin commence par ./ (../ remonterait au dossier parent) et garde son extension .js."
```

## Le même découpage en CommonJS : `module.exports` et `require`

Le CommonJS, il faut aussi savoir le lire, et l'écrire :

- dans un projet créé par `npm init -y`, le réglage par défaut est CommonJS (`"type": "commonjs"`) ;
- les projets plus anciens (*legacy*), et une partie des bibliothèques et des exemples en ligne, sont écrits en CommonJS.

On y partage une fonction en la rangeant dans **`module.exports`**, et on la charge avec **`require`**, qui rend l'objet exporté.

À vous : le même `calc.js` et le même `index.js`, en CommonJS.

```fill
place: stage
file: assets/commonjs.fill.js
solution: assets/commonjs.js
blanks:
  - answers: ["module.exports"]
    case: exact
    hint: "L'objet que require rendra aux autres fichiers : module.…"
  - answers: ["require"]
    case: exact
    hint: "La fonction qui charge un module CommonJS et rend ce qu'il exporte."
```

## Utiliser les modules JS dans son projet

Pour savoir quel système suit un fichier `.js`, Node regarde le champ **`"type"`** du `package.json` le plus proche. Or `npm init -y` (npm 11, livré avec Node 24) écrit `"type": "commonjs"`. Voici deux projets, chacun avec un fichier écrit dans l'autre système.

```scene
lesson: assets/modules-2d.scene.json
step: type
```

Un fichier suit **un seul** système : celui que dit `"type"`, sauf si son extension en impose un autre.

| Le fichier | Comment Node le lit |
|---|---|
| `.js` avec `"type": "module"` | module ES : `import`, `export` |
| `.js` avec `"type": "commonjs"` | CommonJS : `require`, `module.exports` |
| `.mjs` | toujours un module ES |
| `.cjs` | toujours du CommonJS |

Entre fichiers, en revanche, les deux se parlent : un module ES peut importer un fichier CommonJS, et l'inverse marche aussi depuis Node 22.12, avec quelques limites.

Si `package.json` n'a pas de champ `"type"`, Node 24 regarde la syntaxe du fichier et devine. Dans un projet, on préfère `"type": "module"` pour du code neuf.

> ⚖️ **Pourquoi les modules ES pour du code neuf.** C'est le standard du langage : la même syntaxe que dans le navigateur, et `await` utilisable directement dans le fichier. Le prix : `__dirname` n'existe plus (on le remplace par `import.meta.dirname`), et quelques vieilles bibliothèques n'existent qu'en CommonJS.

## Les modules intégrés : `node:fs`, `node:os`, `node:path`

Node est livré avec ses propres modules : les fichiers (`node:fs`), les chemins (`node:path`), le système (`node:os`), le serveur HTTP (`node:http`). Ils s'importent comme les vôtres, avec le préfixe **`node:`** au lieu d'un chemin. Voici les deux côte à côte.

```scene
lesson: assets/modules-2d.scene.json
step: integres
```

Ces imports prennent deux formes. Sans accolades, `import os from "node:os"` prend l'**export par défaut** du module, sous le nom de votre choix. Entre accolades, `import { readdirSync } from "node:fs"` prend un **export nommé**, sous son nom exact. Un module peut proposer les deux : `export default` pour l'un, `export` pour les autres.

> 📖 [Les modules ES dans Node.js](https://nodejs.org/docs/latest-v24.x/api/esm.html) · [Choisir le système : le champ `"type"`](https://nodejs.org/docs/latest-v24.x/api/packages.html#type) · [Les modules CommonJS](https://nodejs.org/docs/latest-v24.x/api/modules.html) · [`import` (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Statements/import)

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "Les modules"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Un projet créé avec `npm init -y` contient `index.js`, qui commence par `import { ajouter } from \"./calc.js\";`. `node index.js` répond `Cannot use import statement outside a module`. Que faire ?"
    answers:
      - "Mettre \"type\": \"module\" dans package.json"
      - "Retirer l'extension : from \"./calc\""
      - "Installer le paquet import avec npm"
    correct: 1
    explanation: "npm init -y écrit \"type\": \"commonjs\" : les .js sont lus en CommonJS, où import n'existe pas. \"type\": \"module\" les fait lire comme des modules ES."
  - prompt: "Quelle ligne est du CommonJS ?"
    answers:
      - "import fs from \"node:fs\";"
      - "const fs = require(\"node:fs\");"
      - "export default fs;"
    correct: 2
    explanation: "require et module.exports sont le CommonJS, le système d'origine de Node. import et export sont les modules ES, ceux du langage."
  - prompt: "`calc.js` contient `export function ajouter…` et rien d'autre. Laquelle de ces lignes l'importe correctement ?"
    answers:
      - "import ajouter from \"./calc.js\";"
      - "import { ajouter } from \"./calc.js\";"
      - "import { ajouter } from \"calc\";"
    correct: 2
    explanation: "ajouter est un export nommé : on l'importe entre accolades, sous son nom. Sans accolades, on demande l'export par défaut, que calc.js n'a pas. Et un fichier à vous se désigne par ./ et son extension."
```

## Récap

- Un **module** est un fichier : ce qu'il **exporte** est public, c'est son **API** ; le reste est privé.
- Les **modules ES** partagent avec **`export`** et prennent avec **`import … from "./fichier.js"`**, extension comprise ; le **CommonJS** fait de même avec `module.exports` et `require`.
- Le champ **`"type"`** de `package.json` décide comment Node lit les `.js` : `"module"` pour `import`, `"commonjs"` (ce qu'écrit `npm init -y`) pour `require` ; **`.mjs`** et **`.cjs`** forcent l'un ou l'autre.
- Le CommonJS se lit encore partout ; un fichier suit un seul système.
- Les modules livrés avec Node s'importent avec le préfixe **`node:`** ; sans accolades l'export par défaut, entre accolades un export nommé.

Pour créer un projet et installer des modules écrits par d'autres : [npm : le projet, ses dépendances et ses scripts](https://byte-layers.com/fr/bits/npm-packages).

```ack
J'ai compris
```
