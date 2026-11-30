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

Un script de trois cents lignes se relit mal, et une fonction utile à deux scripts ne doit pas être copiée deux fois. Node lit chaque fichier comme un module à part : ce qu'il déclare reste chez lui, sauf ce qu'il **exporte**.

## `export` et `import` : partager une fonction entre deux fichiers

`calc.js` marque sa fonction avec **`export`** ; `index.js` la demande avec **`import`**, en donnant le chemin du fichier :

```javascript
// calc.js
export function ajouter(a, b) {
  return a + b;
}
```

Que fait Node quand `index.js` importe cette fonction et qu'on le lance ?

```scene
lesson: assets/modules.scene.json
step: import
```

Le chemin d'un de vos fichiers commence par `./` (le dossier du fichier qui importe) et **garde son extension** : `"./calc.js"`, pas `"./calc"`. Node n'essaie pas de deviner l'extension d'un module ES.

À vous : complétez la ligne d'`index.js` qui importe la fonction.

```fill
place: stage
text: "_____ { ajouter } _____ \"./calc.js\";"
blanks:
  - answers: ["import"]
    hint: "Le mot qui ouvre la ligne : celui qui fait venir quelque chose d'un autre module."
  - answers: ["from"]
    hint: "Le mot anglais qui veut dire « depuis », juste avant le chemin."
```

## Le champ `"type"` : `Cannot use import statement outside a module`

Node connaît deux systèmes de modules : les **modules ES**, ceux d'`import` et `export`, et le **CommonJS**, plus ancien, présenté plus bas. Pour savoir lequel suit un fichier `.js`, il regarde le champ **`"type"`** du `package.json` le plus proche. Or `npm init -y` (npm 11, livré avec Node 24) écrit `"type": "commonjs"`.

```scene
lesson: assets/modules.scene.json
step: type
```

| Le fichier | Comment Node le lit |
|---|---|
| `.js` avec `"type": "module"` | module ES : `import`, `export` |
| `.js` avec `"type": "commonjs"` | CommonJS : `require`, `module.exports` |
| `.mjs` | toujours un module ES |
| `.cjs` | toujours du CommonJS |

Sans aucun `package.json`, Node 24 regarde la syntaxe du fichier et devine. Dans un projet, on préfère le dire : `"type": "module"` pour du code neuf.

> ⚖️ **Pourquoi les modules ES pour du code neuf.** C'est le standard du langage : la même syntaxe que dans le navigateur, et `await` utilisable directement dans le fichier. Le prix : `__dirname` n'existe plus (on le remplace par `import.meta.dirname`), et quelques vieilles bibliothèques n'existent qu'en CommonJS.

## Le CommonJS : `require` et `module.exports`

Avant l'arrivée des modules ES dans le langage, Node avait son propre système, le **CommonJS**. On le croise encore dans beaucoup de projets, d'exemples en ligne et de bibliothèques :

```javascript
// calc.cjs
function ajouter(a, b) {
  return a + b;
}
module.exports = { ajouter };
```

`index.cjs` l'utilise avec `require`. Et que se passe-t-il quand on mélange les deux systèmes, avec un fichier `.js` qui appelle `require` dans un projet en `"type": "module"` ?

```scene
lesson: assets/modules.scene.json
step: commonjs
```

| | Modules ES | CommonJS |
|---|---|---|
| exporter | `export function ajouter…` | `module.exports = { ajouter }` |
| importer | `import { ajouter } from "./calc.js"` | `const { ajouter } = require("./calc.cjs")` |
| dossier du fichier | `import.meta.dirname` | `__dirname` |

Un fichier suit **un seul** système : `require` dans un module ES donne `require is not defined in ES module scope`. Un module ES peut importer un fichier CommonJS ; l'inverse marche aussi depuis Node 22, avec quelques limites.

## Les modules intégrés : `node:fs`, `node:os`, `node:path`

Node est livré avec ses propres modules : les fichiers (`node:fs`), les chemins (`node:path`), le système (`node:os`), le serveur HTTP (`node:http`). Ils s'importent comme les vôtres, avec le préfixe **`node:`** au lieu d'un chemin.

```scene
lesson: assets/modules.scene.json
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
      - "Mettre \"type\": \"module\" dans package.json, ou renommer le fichier en .mjs"
      - "Retirer l'extension : from \"./calc\""
      - "Installer le paquet import avec npm"
    correct: 1
    explanation: "npm init -y écrit \"type\": \"commonjs\" : les .js sont lus en CommonJS, où import n'existe pas. \"type\": \"module\" (ou l'extension .mjs) les fait lire comme des modules ES."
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

- Un **module** est un fichier : il partage avec **`export`**, un autre fichier prend avec **`import … from "./fichier.js"`**, extension comprise.
- Le champ **`"type"`** de `package.json` décide comment Node lit les `.js` : `"module"` pour `import`, `"commonjs"` (ce qu'écrit `npm init -y`) pour `require` ; **`.mjs`** et **`.cjs`** forcent l'un ou l'autre.
- Le **CommonJS** (`require`, `module.exports`, `__dirname`) se lit encore partout ; un fichier suit un seul système.
- Les modules livrés avec Node s'importent avec le préfixe **`node:`** ; sans accolades l'export par défaut, entre accolades un export nommé.

Pour créer un projet et installer des modules écrits par d'autres : [npm : le projet, ses dépendances et ses scripts](https://byte-layers.com/fr/bits/npm-packages).

```ack
J'ai compris
```
