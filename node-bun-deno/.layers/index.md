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

# Trois runtimes pour le même langage

Node.js, Deno et Bun exécutent tous les trois du JavaScript hors du navigateur. Ils diffèrent par le moteur qu'ils
embarquent, le langage dans lequel ils sont écrits et les outils qu'ils fournissent autour. Node.js est le plus ancien ;
Deno et Bun cherchent à rester compatibles avec les programmes écrits pour lui.

## Node.js : du JavaScript qui parle à la machine

**Node.js** embarque **V8**, le moteur JavaScript de Chrome, pour exécuter votre code. Mais le langage JavaScript seul ne sait pas parler à la machine. Comment ça fonctionne ?

```scene
lesson: assets/runtimes.scene.json
step: node
```

Les **API de Node.js** font le pont entre votre code JavaScript et le système : manipuler des fichiers, échanger sur le
réseau… Elles reposent sur du code écrit en **C++**. Derrière elles, **libuv**, une bibliothèque écrite en **C**,
transmet la demande au système d'exploitation et **gère l'attente** : pendant qu'un fichier se lit ou qu'une réponse
arrive du réseau, le JavaScript continue.

C'est ce qui fait Node.js : **la simplicité du JavaScript** pour écrire le programme, et **du code natif rapide**
(C et C++) pour tout ce qui touche au système. On peut même y brancher ses propres modules écrits en C++, les
**addons**, quand une partie doit aller plus vite.

En 2010 arrive **npm** : un registre en ligne de **paquets**, du code réutilisable publié par d'autres, et l'outil `npm`
qui les installe dans un projet.

## Deno : TypeScript sans réglage, et rien sans permission

En 2018, Ryan Dahl, l'auteur de Node.js, présente **Deno**, un nouveau runtime qui reprend ce qu'il a appris avec le premier.

```scene
lesson: assets/runtimes.scene.json
step: deno
```

Deno garde **V8**, mais son cœur est écrit en **Rust**. Il lance un fichier **TypeScript** (du JavaScript avec des types) tel quel, sans outil à installer. Surtout, un script n'a **aucun accès** par défaut : ni disque, ni réseau, ni variables d'environnement. Quand il en demande un, Deno le met en pause et vous pose la question dans le terminal ; sans terminal pour répondre, ou avec l'option `--no-prompt`, il refuse. Vous pouvez aussi donner la **permission** d'avance au lancement (`--allow-read` pour lire des fichiers). Un code inconnu ne touche ainsi qu'à ce que vous avez accepté.

## Bun : un autre moteur, et les outils dans le même programme

Node.js et Deno partagent le même moteur, V8. **Bun**, de Jarred Sumner, sorti en version 1.0 en 2023, change jusqu'au moteur.

```scene
lesson: assets/runtimes.scene.json
step: bun
```

Il n'embarque pas V8 mais **JavaScriptCore**, le moteur de Safari, et son cœur est écrit en **Rust**, comme celui de Deno. Il regroupe dans **un seul programme** ce qui demande plusieurs outils avec Node.js : installer des paquets, lancer des tests, assembler le code avant de le livrer. Ses arguments sont la vitesse et la simplicité.

> 📜 **Repère historique : Bun, de Zig à Rust**
>
> Jusqu'à sa version 1.3, le cœur de Bun est écrit en **Zig**, un langage proche du C. En décembre 2025, **Anthropic**
> rachète Bun. En 2026, l'équipe réécrit tout le cœur en **Rust**, en une dizaine de jours, avec l'aide d'agents d'IA.
> La version 1.4, sortie en août 2026, est la première écrite en Rust. Le moteur, lui, reste JavaScriptCore.

## Le même langage, des API proches, des choix différents

Node.js, Deno et Bun ne sont pas trois langages : un script qui n'utilise que le langage et les API communes tourne
sur les trois.

```scene
lesson: assets/runtimes.scene.json
step: compare
```

`console` et `fetch`, par exemple, sont des API communes. Deno et Bun savent aussi installer des **paquets npm** et imitent une grande partie des API de Node.js. Ce qui les sépare, ce sont des choix : l'ancienneté et l'habitude des équipes pour Node.js, la sécurité par défaut pour Deno, les outils intégrés pour Bun.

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

> 📜 **Repère historique : pourquoi du JavaScript sur un serveur ?**
>
> En 2008, Google sort Chrome et son moteur **V8**, rapide et libre. En 2009, **Ryan Dahl** présente Node.js. Les
> serveurs web de l'époque consacrent souvent un fil d'exécution à chaque connexion, et ce fil attend sans rien faire
> pendant chaque lecture de disque ou de réseau. Ryan Dahl veut un serveur qui **n'attend jamais** : il lance la
> demande, passe à la suite, et traite la réponse quand elle arrive. JavaScript s'y prête : dans le navigateur, on
> y réagit déjà à des événements (un clic, une réponse du serveur) avec des fonctions appelées plus tard, et le langage
> n'a pas de vieilles bibliothèques qui bloquent. Des millions de développeurs web le connaissent déjà : le même
> langage sert désormais des deux côtés. npm suit en 2010, et le registre devient le plus grand du monde.

> 📖 [À propos de Node.js (nodejs.org)](https://nodejs.org/en/about) · [La documentation de Deno : les permissions (docs.deno.com)](https://docs.deno.com/runtime/fundamentals/security/) · [La documentation de Bun (bun.com)](https://bun.com/docs)

## Récap

- **Node.js** (2009) : le moteur **V8** pour exécuter le JavaScript, les **API de Node.js** et **libuv** (en C) pour parler au système sans attendre, et le registre de paquets **npm** (2010). Le plus ancien des trois.
- **Deno** (2018, du même auteur) : V8 et un cœur en **Rust**, **TypeScript** sans réglage, et **aucun accès** sans permission.
- **Bun** (1.0 en 2023) : le moteur **JavaScriptCore** et un cœur en **Rust**, avec paquets, tests et assemblage dans le même programme.
- Le langage est le même partout ; Deno et Bun lisent aussi les paquets npm et imitent une grande partie des API de Node.js.
- On choisit selon ce qui compte : l'existant et l'habitude, la sécurité par défaut, les outils fournis.

Pour comprendre pourquoi Node.js est à l'aise avec beaucoup de requêtes à la fois : [Entrées-sorties bloquantes et non bloquantes](https://byte-layers.com/fr/bits/blocking-io).

```ack
J'ai compris
```
