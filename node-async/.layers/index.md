---
title: "La boucle d'événements : callback, promesse, async et await"
description: "Comment Node fait plusieurs choses sur un seul fil : V8 délègue les entrées-sorties aux API de Node, la boucle d'événements rend les callbacks quand la pile est vide. Du callback à la promesse, puis à async et await ; ce qui bloque Node (readFileSync, une boucle de calcul) ; le piège de l'await oublié."
tags:
  - bit
  - nodejs
  - asynchrone
difficulty: beginner
duration: 15
requires: "0.10.0"
contract:
  goal: "Comprendre la boucle d'événements et écrire du code asynchrone avec async et await sans bloquer Node."
  level: beginner
  profile: [learner]
  knows: ["lancer un script avec node fichier.js", "les modules : import et export", "JavaScript : fonctions, fonctions fléchées", "lire un fichier avec readFileSync"]
  subject: ["asynchrone", "un seul fil (thread)", "pile d'exécution", "boucle d'événements", "file des callbacks", "libuv", "callback", "promesse, .then", "async, await", "await au niveau du module", "bloquer : readFileSync, boucle de calcul", "Promise { <pending> }"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Node exécute votre code sur **un seul fil**, une instruction à la fois, et pourtant il peut attendre un fichier, une réponse réseau et un minuteur en même temps. Vous verrez comment : V8 **délègue** ce qui est lent, et la **boucle d'événements** lui rend la suite quand elle est prête. Vous saurez passer du callback à la promesse, puis à `async` et `await`, reconnaître ce qui bloque Node, et éviter l'`await` oublié.

**Prérequis** : lire un fichier avec `readFileSync` ([Lire et écrire des fichiers avec Node](https://byte-layers.com/fr/bits/node-fs-paths)) et les fonctions fléchées de JavaScript. Pourquoi des entrées-sorties non bloquantes rendent un serveur rapide : [Pourquoi Node est rapide pour les E/S](https://byte-layers.com/fr/bits/blocking-io).

# Attendre sans bloquer : la boucle d'événements

Lire un fichier prend un millième de seconde, une réponse d'API un dixième : des milliers de fois plus qu'un calcul. Si Node attendait sans rien faire, un serveur ne répondrait qu'à une personne à la fois. Node n'attend pas : il confie l'attente au système et continue.

## Un seul fil, et Node qui délègue

`readFile` (sans `Sync`), du module `node:fs`, prend en dernier argument une fonction, le **callback** : la fonction à rappeler quand le fichier sera lu. Un script affiche `1. avant`, lance la lecture, puis affiche `2. après` ; son callback affiche `3. lu`. Dans quel ordre s'écrivent ces trois lignes ?

```scene
lesson: assets/event-loop.scene.json
step: callback
```

`2. après` s'écrit avant `3. lu`. V8 ne lit pas le disque. Il passe la demande aux **API de Node**, qui la confient au système grâce à la bibliothèque **libuv**, puis il continue. Quand la lecture est finie, le callback entre dans la **file d'attente**. La **boucle d'événements** tourne tant qu'il reste quelque chose à attendre : dès que la pile d'exécution est vide, elle donne à V8 la fonction suivante de la file.

## Du callback à la promesse

Un callback dans un callback dans un callback devient vite illisible. Le module **`node:fs/promises`** propose les mêmes fonctions, qui rendent une **promesse** (*Promise*) : un objet qui représente un résultat à venir. **`.then(fonction)`** donne ce qu'il faudra faire du résultat :

```javascript
// avec un callback
import { readFile } from "node:fs";
readFile("data/emprunts.csv", "utf8", (err, texte) => {
  if (err) { console.error(err.message); return; }
  console.log(texte.length);
});
```

Et voici la même lecture écrite avec une promesse, qui sépare le résultat et l'erreur :

```javascript
// avec une promesse
import { readFile } from "node:fs/promises";
readFile("data/emprunts.csv", "utf8")
  .then((texte) => console.log(texte.length))
  .catch((err) => console.error(err.message));
```

L'erreur ne passe plus par un premier argument `err` : elle arrive dans **`.catch`**. L'ordre d'exécution, lui, ne change pas : la fonction du `.then` passe par la file, comme le callback.

À vous : complétez la ligne qui donne la fonction à exécuter quand la promesse est tenue.

```fill
place: stage
text: "readFile(\"data/emprunts.csv\", \"utf8\")._____((texte) => console.log(texte));"
blanks:
  - answers: ["then"]
    hint: "Le mot anglais qui veut dire « ensuite » : « quand c'est prêt, ensuite fais ceci »."
```

## `async` et `await` : la même chose, de haut en bas

Dans une fonction déclarée **`async`**, le mot **`await`** devant une promesse **met la fonction en pause** jusqu'au résultat, puis la reprend à la ligne suivante. Le code se lit de haut en bas, comme du code synchrone.

```scene
lesson: assets/event-loop.scene.json
step: await
```

Seule la fonction `charger` s'arrête : `chargement lancé` s'écrit pendant la lecture. Une erreur se rattrape avec `try { … } catch (err) { … }` autour de l'`await`.

Dans un module ES, `await` s'écrit aussi **hors de toute fonction**, directement dans le fichier : c'est l'**await au niveau du module**. C'est pratique pour un script qui lit un fichier ou appelle une API, puis s'arrête :

```javascript
const texte = await readFile("data/emprunts.csv", "utf8");
console.log(texte.length);
```

## Ce qui bloque Node

Tout ce qui s'exécute dans V8 occupe le seul fil. Une boucle de calcul de deux secondes **bloque tout** : même un minuteur prêt doit attendre que la pile se vide.

```scene
lesson: assets/event-loop.scene.json
step: bloque
```

Ce n'est pas un défaut de `setTimeout` : c'est le prix d'un seul fil. Les fonctions **`Sync`** (`readFileSync`, `writeFileSync`) bloquent de la même façon, le temps de l'opération. Pour un script qui lit un fichier puis s'arrête, aucune importance ; dans un **serveur**, chaque milliseconde bloquée retarde toutes les autres requêtes. D'où la règle : dans un serveur, on utilise les versions asynchrones, et un vrai gros calcul se déplace ailleurs (un *worker*, un autre service).

## L'`await` oublié : `Promise { <pending> }`

Une fonction qui rend une promesse la rend **tout de suite**. Sans `await`, la variable reçoit la promesse elle-même, pas le résultat.

```scene
lesson: assets/event-loop.scene.json
step: oubli
```

`Promise { <pending> }` (« en attente ») dans la console signale presque toujours un `await` oublié. Même chose avec `fetch` : sans `await`, `reponse.ok` vaut `undefined`, parce que `reponse` est une promesse et pas encore une réponse.

> 📖 [La boucle d'événements de Node.js (doc officielle)](https://nodejs.org/en/learn/asynchronous-work/event-loop-timers-and-nexttick) · [Ne pas bloquer la boucle d'événements](https://nodejs.org/en/learn/asynchronous-work/dont-block-the-event-loop) · [`fs/promises`](https://nodejs.org/docs/latest-v24.x/api/fs.html#promises-api) · [async et await (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Statements/async_function)

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "La boucle d'événements"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Un script écrit `console.log(\"A\")`, puis `readFile(fichier, \"utf8\", () => console.log(\"B\"))`, puis `console.log(\"C\")`. Dans quel ordre s'affichent les lettres ?"
    answers:
      - "A, B, C"
      - "A, C, B"
      - "B, A, C"
    correct: 2
    explanation: "readFile délègue la lecture et rend la main : C s'exécute tout de suite. Le callback passe par la file d'attente, et ne s'exécute qu'une fois la pile vide : B vient en dernier."
  - prompt: "Un serveur Node appelle `readFileSync` sur un gros fichier à chaque requête. Quel est le problème ?"
    answers:
      - "Aucun, readFileSync est plus rapide que readFile"
      - "Pendant chaque lecture, le seul fil est bloqué : les autres requêtes attendent"
      - "readFileSync ne peut pas lire de gros fichiers"
    correct: 2
    explanation: "Les fonctions Sync bloquent V8 le temps de l'opération. Sur un seul fil, rien d'autre ne s'exécute pendant ce temps : toutes les requêtes en cours sont retardées."
  - prompt: "`const reponse = fetch(url); console.log(reponse);` affiche `Promise { <pending> }`. Que faut-il écrire ?"
    answers:
      - "const reponse = await fetch(url);"
      - "const reponse = fetch(url).json();"
      - "const reponse = new Promise(fetch(url));"
    correct: 1
    explanation: "fetch rend une promesse tout de suite. await attend son résultat, la réponse ; dans un module ES, il s'écrit même hors de toute fonction."
```

## Récap

- Node exécute votre code sur **un seul fil** : V8 **délègue** les entrées-sorties (disque, réseau, minuteurs) aux API de Node et à **libuv**, puis continue.
- Ce qui est prêt entre dans la **file des callbacks** ; la **boucle d'événements** le donne à V8 dès que la pile est vide.
- **Callback**, **promesse** (`.then`, `.catch`), **`async` / `await`** : trois écritures du même mécanisme ; `await` met en pause **la fonction**, pas Node.
- Une boucle de calcul ou une fonction **`Sync`** bloque tout ; dans un serveur, on prend les versions asynchrones.
- **`Promise { <pending> }`** : il manque un `await`.

Pour voir un `.ts` lancé directement par Node : [TypeScript lancé par Node](https://byte-layers.com/fr/bits/node-typescript). Pour pratiquer `await fetch` dans un vrai script : le lab [Premiers scripts avec Node.js](https://byte-layers.com/fr/labs/node-first-steps-lab).

```ack
J'ai compris
```
