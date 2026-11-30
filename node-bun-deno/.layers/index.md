---
title: "Node.js, Deno et Bun : trois runtimes JavaScript"
description: "Trois programmes savent exécuter du JavaScript hors du navigateur. Node.js (2009, V8, libuv, npm), Deno (du même auteur, TypeScript et permissions), Bun (JavaScriptCore, tout-en-un) : ce qu'ils ont en commun, ce qui les distingue, et pourquoi on choisit l'un ou l'autre."
tags:
  - bit
  - javascript
  - nodejs
difficulty: beginner
duration: 10
requires: "0.10.0"
contract:
  goal: "Savoir ce que sont Node, Deno et Bun, ce qu'ils ont en commun et pourquoi on choisit l'un ou l'autre."
  level: discovery
  profile: [learner]
  knows: ["savoir qu'un moteur JavaScript a besoin d'un hôte, et qu'un runtime est un hôte hors du navigateur"]
  subject: ["Node.js", "Deno", "Bun", "V8", "JavaScriptCore", "libuv", "npm", "paquet", "permissions", "TypeScript"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Pour exécuter du JavaScript hors du navigateur, il faut un **runtime** : un programme qui embarque un moteur JavaScript et donne au script accès au système. Il en existe trois répandus : **Node.js**, **Deno** et **Bun**. Ce bit dit d'où vient chacun, ce qu'il a dans le ventre, et ce qui pousse à choisir l'un ou l'autre. Node.js est le plus répandu des trois ; savoir reconnaître les deux autres vous évitera de les confondre en lisant une documentation ou une offre d'emploi.

**Prérequis** : savoir ce qu'est un moteur JavaScript et un runtime, par exemple avec le bit [Le moteur JavaScript et son hôte](https://byte-layers.com/fr/bits/js-engine-runtime).

# Node.js, Deno et Bun

Les trois exécutent le même langage. Ils diffèrent par le moteur qu'ils embarquent, la langue dans laquelle ils sont écrits, et ce qu'ils fournissent autour.

## Node.js : V8 sorti du navigateur, libuv et npm

En 2009, Ryan Dahl présente un programme qui sort le moteur de Chrome du navigateur, pour écrire des serveurs en JavaScript. Voici de quoi il est fait :

```scene
lesson: assets/runtimes.scene.json
step: node
```

**Node.js** embarque **V8**, le moteur de Chrome, et des **API pour le système** : fichiers, réseau, processus. **libuv**, une bibliothèque écrite en C, gère les attentes (un fichier à lire, une réponse du réseau) pendant que le JavaScript continue. En 2010 arrive **npm** : un registre en ligne de **paquets**, du code réutilisable publié par d'autres, et l'outil `npm` qui les installe dans un projet. Node.js est le plus ancien des trois, et Deno comme Bun savent lancer une grande partie des programmes écrits pour lui.

## Deno : TypeScript sans réglage, et rien sans permission

En 2018, le même Ryan Dahl présente **Deno**, pour corriger ce qu'il regrette de Node.js. Regardez un script qui veut lire un fichier :

```scene
lesson: assets/runtimes.scene.json
step: deno
```

Deno garde **V8**, mais son cœur est écrit en **Rust**. Il lance un fichier **TypeScript** (du JavaScript avec des types) tel quel, sans outil à installer. Surtout, un script n'a **aucun accès** par défaut : ni disque, ni réseau, ni variables d'environnement. Quand il en demande un, Deno le met en pause et vous pose la question dans le terminal ; sans terminal pour répondre, ou avec l'option `--no-prompt`, il refuse. Vous pouvez aussi donner la **permission** d'avance au lancement (`--allow-read` pour lire des fichiers). Un code inconnu ne touche ainsi qu'à ce que vous avez accepté.

## Bun : un autre moteur, et les outils dans le même programme

Node.js et Deno partagent le même moteur, V8. **Bun**, de Jarred Sumner, sorti en version 1.0 en 2023, change jusqu'au moteur, et regroupe les outils :

```scene
lesson: assets/runtimes.scene.json
step: bun
```

Bun n'embarque pas V8 mais **JavaScriptCore**, le moteur de Safari, et son cœur est écrit en **Zig**, un langage proche du C. Il regroupe dans **un seul programme** ce qui demande plusieurs outils avec Node.js : installer des paquets, lancer des tests, assembler le code avant de le livrer. Ses arguments sont la vitesse et la simplicité.

## Le même langage, des API proches, des choix différents

Les trois ne sont pas trois langages : un script qui n'utilise que le langage et les API communes tourne partout.

```scene
lesson: assets/runtimes.scene.json
step: compare
```

Le langage est le même, et `console` ou `fetch` existent dans les trois. Deno et Bun savent aussi installer des **paquets npm** et imitent une grande partie des API de Node.js. Ce qui les sépare, ce sont des choix : l'ancienneté et l'habitude des équipes pour Node.js, la sécurité par défaut pour Deno, les outils intégrés pour Bun.

> 💡 **Remarque.** Ces trois projets évoluent vite, et chacun reprend les bonnes idées des autres : Node.js sait aujourd'hui lancer un fichier TypeScript simple, et propose un modèle de permissions. Avant de choisir, lisez les notes de version du moment.

## À toi : quel runtime pour quel besoin ?

Trois situations réelles. Pour chacune, quel runtime correspond le mieux à ce qui est demandé ?

```quiz
title: "Quel runtime pour quel besoin ?"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Une équipe reprend une application serveur écrite en JavaScript il y a cinq ans, avec ses paquets npm. Quel runtime a le plus de chances de la lancer sans rien changer ?"
    answers:
      - "Node.js : c'est pour lui qu'elle a été écrite"
      - "Deno : il lance tout fichier sans permission"
      - "Bun : il n'utilise pas les paquets npm"
    correct: 1
    explanation: "Une application écrite pour Node.js tourne d'abord sur Node.js. Deno et Bun en lancent une grande partie, mais la compatibilité n'est pas totale."
  - prompt: "Vous lancez un script trouvé en ligne, et vous voulez être sûr qu'il ne lira pas vos fichiers. Quel runtime le garantit par défaut ?"
    answers:
      - "Node.js"
      - "Deno, qui refuse tout accès non autorisé"
      - "Aucun : un script a toujours accès à tout"
    correct: 2
    explanation: "Deno ne donne aucun accès au disque, au réseau ni aux variables d'environnement sans votre accord : une option au lancement (`--allow-read`), ou un oui à la question qu'il pose dans le terminal."
  - prompt: "Bun et Node.js exécutent le même bonjour.js. Qu'est-ce qui diffère entre eux ?"
    answers:
      - "Le langage : Bun a sa propre syntaxe"
      - "Le moteur : JavaScriptCore pour Bun, V8 pour Node.js"
      - "Rien du tout"
    correct: 2
    explanation: "Le langage est le même. Bun embarque JavaScriptCore, le moteur de Safari ; Node.js et Deno embarquent V8, celui de Chrome."
```

> 📖 [À propos de Node.js (nodejs.org)](https://nodejs.org/en/about) · [La documentation de Deno : les permissions (docs.deno.com)](https://docs.deno.com/runtime/fundamentals/security/) · [La documentation de Bun (bun.com)](https://bun.com/docs)

## Récap

- **Node.js** (2009) : le moteur **V8**, des API pour le système, **libuv** pour les attentes, et le registre de paquets **npm** (2010). Le plus ancien des trois.
- **Deno** (2018, du même auteur) : V8 et un cœur en **Rust**, **TypeScript** sans réglage, et **aucun accès** sans permission.
- **Bun** (1.0 en 2023) : le moteur **JavaScriptCore** et un cœur en **Zig**, avec paquets, tests et assemblage dans le même programme.
- Le langage est le même partout ; Deno et Bun lisent aussi les paquets npm et imitent une grande partie des API de Node.js.
- On choisit selon ce qui compte : l'existant et l'habitude, la sécurité par défaut, les outils fournis.

Pour comprendre pourquoi Node.js est à l'aise avec beaucoup de requêtes à la fois : [Entrées-sorties bloquantes et non bloquantes](https://byte-layers.com/fr/bits/blocking-io).

```ack
J'ai compris
```
