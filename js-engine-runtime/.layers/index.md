---
title: "Le moteur JavaScript et son hôte : du navigateur à Node.js"
description: "Le JavaScript ne s'exécute pas tout seul : un moteur le lit, et un hôte lui donne de quoi agir. Dans le navigateur, un moteur de rendu, un moteur JavaScript et les API de la page ; avec Node.js, le même moteur et les API du système. Ce qui marche partout, ce qui reste à l'hôte."
tags:
  - bit
  - javascript
  - nodejs
difficulty: beginner
duration: 12
requires: "0.10.0"
contract:
  goal: "Comprendre que le JavaScript a besoin d'un hôte, et ce qui change quand l'hôte n'est plus le navigateur mais la machine."
  level: discovery
  profile: [learner]
  knows: ["avoir déjà vu un peu de JavaScript dans une page web ou dans la console d'un navigateur"]
  subject: ["moteur JavaScript", "moteur de rendu", "hôte", "API du navigateur", "DOM", "runtime", "Node.js", "V8", "ECMAScript"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Le JavaScript est né dans le navigateur, mais il tourne aussi sans aucune fenêtre : le serveur qui répond aux requêtes d'un site, un outil en ligne de commande comme `npm`, un script qui renomme des fichiers sur votre poste. Ce bit montre ce qui le rend possible : un **moteur** qui comprend le langage, et un **hôte** qui lui donne de quoi agir. Vous saurez dire ce que fait chaque morceau du navigateur, ce qu'est un **runtime** comme Node.js, et prévoir ce qu'un script pourra faire dans l'un ou dans l'autre.

**Prérequis** : avoir déjà vu un peu de JavaScript, par exemple avec le bit [La console JavaScript](https://byte-layers.com/fr/bits/js-console).

# Le moteur JavaScript et son hôte

Un fichier `.js` n'est que du texte. Pour qu'il fasse quelque chose, il faut un programme qui le lise et l'exécute, et un environnement qui lui donne accès à une page, à des fichiers ou au réseau.

## Un moteur JavaScript lit le code et l'exécute

Le **moteur JavaScript** est le programme qui lit le code et l'exécute, instruction par instruction.

```scene
lesson: assets/engine-host.scene.json
step: engine
```

Le moteur comprend **le langage** : calculer, comparer, ranger des valeurs dans des variables et des tableaux. Chaque navigateur a le sien : **V8** dans Chrome et Edge, **SpiderMonkey** dans Firefox, **JavaScriptCore** dans Safari. Tous suivent la même norme, **ECMAScript**, d'où le même résultat partout. Mais un moteur seul n'affiche rien et ne lit aucun fichier : il a besoin d'un **hôte**, le programme qui l'embarque.

## Le navigateur : un moteur de rendu, un moteur JavaScript, des API

Le premier hôte (environnement d'exécution du JavaScript), c'est le navigateur. Une page lui arrive en plusieurs
parties ou fichiers : le HTML, le CSS et le JS. Pour les traiter, le navigateur contient deux moteurs : un **moteur de
rendu**, qui dessine la page à partir du HTML et du CSS, et un **moteur JavaScript**, qui exécute les scripts. Il prête
aussi des outils au moteur JavaScript, par exemple `document`, qui permet au script de modifier la page.

```scene
lesson: assets/browser.scene.json
step: browser
```

Ces outils s'appellent les **API du navigateur** (*Application Programming Interface* : des objets et des fonctions
que l'hôte met à disposition). Le moteur JavaScript ne dessine rien : pour changer la page, il passe par elles.
`document`, la page vue par le script, s'appelle le **DOM** (*Document Object Model*). Il y a aussi `window` pour la
fenêtre, `fetch` pour le réseau et `console` pour afficher des messages.

## À toi : qui fait quoi dans le navigateur ?

Trois situations dans une page web. Pour chacune, qui s'en charge ?

```quiz
title: "Qui fait quoi dans le navigateur ?"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Le navigateur reçoit le HTML et le CSS d'une page, et l'affiche avec ses couleurs. Qui dessine la page ?"
    answers:
      - "Le moteur JavaScript"
      - "Le moteur de rendu"
      - "La console"
    correct: 2
    explanation: "Le moteur de rendu lit le HTML et le CSS, et dessine la page. Le moteur JavaScript n'intervient que s'il y a un script."
  - prompt: "Un script calcule `prix * 2`. Qui fait le calcul ?"
    answers:
      - "Le moteur JavaScript, tout seul"
      - "Le moteur de rendu"
      - "Le DOM"
    correct: 1
    explanation: "Calculer fait partie du langage : le moteur JavaScript le fait sans aide de l'hôte."
  - prompt: "Un script écrit `document.querySelector(\"h1\")` pour trouver le titre. D'où vient `document` ?"
    answers:
      - "Du langage JavaScript, comme `let` ou `function`"
      - "Des API du navigateur : c'est le DOM, que l'hôte prête au script"
      - "Du moteur de rendu, qui l'exécute"
    correct: 2
    explanation: "`document` n'est pas dans le langage : c'est une API que le navigateur fournit. Un autre hôte ne l'a pas forcément."
```

## Un runtime : le moteur JavaScript et les API du système

Un **runtime** (environnement d'exécution) est un hôte qui sort le JavaScript du navigateur : un programme qui tourne sur la machine et embarque un moteur. **Node.js** est le plus ancien des runtimes répandus aujourd'hui.

```scene
lesson: assets/engine-host.scene.json
step: node
```

Dans un **terminal** (la fenêtre où l'on tape des commandes), `node script.js` lance Node.js, qui confie le script à son moteur JavaScript (il embarque **V8**, le moteur JavaScript de Chrome). Le moteur est donc le même, mais les API, elles, changent.

Node.js a **ses propres API**, des fonctions que le navigateur n'a pas : lire et écrire des fichiers (`fs`), parler au réseau (`http`), connaître le programme lancé (`process`). Elles s'appuient sur du C et du C++. À l'inverse, les API du navigateur n'existent pas dans Node.js : ni `document`, ni `window`, ni `alert`. Un script comme `dom.js`, qui s'en sert, s'arrête sur une erreur : `ReferenceError: document is not defined`.

## Le langage suit le moteur, les API restent à l'hôte

Un même fichier peut donc marcher dans les deux hôtes, ou casser dans l'un d'eux. Tout dépend de ce qu'il utilise.

```scene
lesson: assets/engine-host.scene.json
step: everywhere
```

Le **langage** (variables, fonctions, tableaux, objets, `JSON`) marche partout : c'est le moteur qui le comprend. `console` et `fetch` existent dans les deux hôtes : chacun fournit les siens, **sous le même nom**. Le reste dépend de l'hôte : `document` et `window` seulement dans le navigateur, `fs` et `process` seulement dans Node.js.

## À toi : ce script tourne-t-il avec Node.js ?

Pour chaque morceau de code, prévoyez ce qui se passe quand on le lance avec `node`, dans un terminal.

```quiz
title: "Ce script tourne-t-il avec Node.js ?"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "`const livres = [\"Dune\", \"Fondation\"]; console.log(livres.length);`"
    answers:
      - "Il affiche 2"
      - "Il s'arrête sur une erreur : console n'existe que dans le navigateur"
      - "Il n'affiche rien : il n'y a pas de page"
    correct: 1
    explanation: "Un tableau et sa longueur, c'est le langage ; console existe aussi dans Node.js. Le script affiche 2 dans le terminal."
  - prompt: "`document.title = \"Bonjour\";`"
    answers:
      - "Il change le titre de la fenêtre du terminal"
      - "Il s'arrête : ReferenceError, document is not defined"
      - "Il ne fait rien, sans erreur"
    correct: 2
    explanation: "document est une API du navigateur, le DOM. Node.js ne la fournit pas : le nom est inconnu, d'où la ReferenceError."
  - prompt: "`console.log(process.version);`"
    answers:
      - "Il affiche la version de Node.js, par exemple v24.22.3"
      - "Il s'arrête : process n'est pas défini"
      - "Il affiche la version du navigateur"
    correct: 1
    explanation: "process est une API de Node.js : elle décrit le programme lancé. C'est l'inverse dans un navigateur, où process n'existe pas."
```

> 📖 [Qu'est-ce que JavaScript ? (MDN)](https://developer.mozilla.org/fr/docs/Learn_web_development/Core/Scripting/What_is_JavaScript) · [Les API Web (MDN)](https://developer.mozilla.org/fr/docs/Web/API) · [Introduction à Node.js (nodejs.org)](https://nodejs.org/en/learn/getting-started/introduction-to-nodejs)

## Récap

- Un **moteur JavaScript** lit le code et l'exécute : V8, SpiderMonkey, JavaScriptCore. Tous suivent la norme **ECMAScript**.
- Le moteur a besoin d'un **hôte**, qui lui donne de quoi agir.
- Le **navigateur** réunit un **moteur de rendu** (HTML, CSS), un moteur JavaScript et les **API du navigateur**, dont le **DOM** (`document`).
- Un **runtime** comme **Node.js** embarque le moteur V8 avec des **API du système** (`fs`, `http`, `process`), sans page ni DOM.
- Le langage, `console` et `fetch` marchent dans les deux hôtes ; `document` et `window` restent au navigateur, `fs` et `process` à Node.js.

Pour voir que Node.js n'est pas le seul runtime : [Node.js, Deno et Bun : trois runtimes JavaScript](https://byte-layers.com/fr/bits/node-bun-deno). Pour le constater sur votre machine : [Le même script dans le navigateur et avec Node.js](https://byte-layers.com/fr/labs/js-runtimes-lab).

```ack
J'ai compris
```
