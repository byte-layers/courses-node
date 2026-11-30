---
title: "Les événements de Node : faire communiquer des modules"
description: "Deux modules peuvent se parler sans s'importer : l'un émet un événement sur un bus, l'autre l'écoute. EventEmitter, on et emit, l'appel synchrone des écouteurs, l'écouteur inscrit trop tard, l'événement error qui arrête le programme, puis un exercice pour brancher un lecteur et un journal."
tags:
  - bit
  - nodejs
  - events
difficulty: beginner
duration: 15
requires: "0.9.0"
contract:
  goal: "Faire communiquer deux modules par des événements, sans qu'ils se connaissent."
  level: beginner
  profile: [learner]
  knows: ["les modules ES : import et export", "les fonctions fléchées", "lancer un script avec node"]
  subject: ["événement", "EventEmitter", "on", "emit", "écouteur", "couplage", "événement error"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Dans un programme fait de plusieurs modules, l'un doit souvent prévenir les autres : « un fichier est lu », « un emprunt est arrivé ». S'il les appelle lui-même, il doit tous les connaître. Avec des **événements**, il annonce ce qui se passe sur un **bus**, et ceux que ça intéresse écoutent. Vous saurez créer ce bus avec `EventEmitter`, émettre et écouter, éviter les deux pièges courants, et brancher deux modules dans un petit exercice.

**Prérequis** : [Les modules : import et export](https://byte-layers.com/fr/bits/node-modules).

# Les événements de Node

L'exemple : un programme qui traite des emprunts de bibliothèque. Un module `reader.mjs` lit les emprunts ; un module `logger.mjs` les écrit dans un journal ; un module `stats.mjs` les compte.

## Un module qui appelle les autres doit tous les connaître

La façon directe : `reader` importe `logger` et appelle sa fonction pour chaque emprunt. Puis on veut des statistiques, et il faut rouvrir `reader` pour y ajouter un deuxième import et un deuxième appel :

```javascript
// reader.mjs, version directe
import { log } from "./logger.mjs";
import { count } from "./stats.mjs";

for (const loan of loans) {
  log(loan);
  count(loan);
}
```

La scène montre ce que devient `reader` à chaque besoin ajouté :

```scene
lesson: assets/events.scene.json
step: coupling
```

`reader` sait lire des emprunts, mais il connaît aussi tous ceux qui s'en servent : c'est un **couplage** fort. Chaque nouveau besoin le modifie, et on ne peut pas le réutiliser ailleurs sans emporter `logger` et `stats`.

## Le bus : émettre un nom, appeler ceux qui écoutent

Node fournit le bus : la classe **`EventEmitter`**, du module `node:events`. On y **écoute** un événement par son nom avec **`on(nom, fonction)`**, et on l'**émet** avec **`emit(nom, données)`** : le bus appelle chaque fonction inscrite sous ce nom, l'**écouteur**, avec les données.

```javascript
import { EventEmitter } from "node:events";

const bus = new EventEmitter();
bus.on("loan", (loan) => console.log("journal :", loan.title));
bus.on("loan", (loan) => console.log("statistiques : +1 pour", loan.title));

console.log("avant");
bus.emit("loan", { title: "Dune" });
console.log("après");
```

Lancé avec `node`, ce programme affiche ses quatre lignes dans cet ordre :

```text
avant
journal : Dune
statistiques : +1 pour Dune
après
```

La scène suit l'emprunt, du lecteur aux deux écouteurs :

```scene
lesson: assets/events.scene.json
step: emit
```

Les écouteurs sont appelés dans l'ordre où ils se sont inscrits, et **tout de suite** : `emit` ne rend la main qu'après le dernier, d'où `après` en fin de sortie. `reader` n'importe plus personne ; il reçoit le bus et émet. Ajouter les statistiques ne touche plus à son code.

## Un écouteur inscrit après l'émission ne reçoit rien

Un événement n'est gardé nulle part : s'il n'y a pas d'écouteur au moment de `emit`, il est perdu. Ce programme n'affiche que `fin` :

```javascript
const bus = new EventEmitter();
bus.emit("loan", { title: "Dune" });
bus.on("loan", (loan) => console.log("reçu :", loan.title));
console.log("fin");
```

La scène montre l'emprunt qui arrive sur un bus vide :

```scene
lesson: assets/events.scene.json
step: late
```

`emit` rend `false` quand personne n'écoute, sans erreur ni message. La règle en découle : dans le fichier qui branche les modules, on inscrit d'abord ceux qui écoutent, et on démarre en dernier celui qui émet.

## L'événement `error` sans écouteur arrête le programme

Un nom est à part : **`error`**. Émis sans aucun écouteur, il est levé comme une exception, et le programme s'arrête avec le code 1 :

```text
$ node erreur.mjs
file:///…/erreur.mjs:3
bus.emit("error", new Error("fichier illisible"));
                  ^

Error: fichier illisible
    at file:///…/erreur.mjs:3:19
Emitted 'error' event at:
    at file:///…/erreur.mjs:3:5
```

La scène compare le bus sans écouteur `error`, puis avec :

```scene
lesson: assets/events.scene.json
step: error
```

Pour un programme qui doit continuer (un fichier illisible ne doit pas empêcher de lire le suivant), on inscrit toujours un écouteur `error`, qui écrit le message sur la sortie d'erreur : `bus.on("error", (error) => console.error("erreur :", error.message))`.

> 📖 [Les événements de Node : `EventEmitter`](https://nodejs.org/api/events.html#class-eventemitter) · [`emitter.on`](https://nodejs.org/api/events.html#emitteroneventname-listener) · [`emitter.emit`](https://nodejs.org/api/events.html#emitteremiteventname-args) · [L'événement `error`](https://nodejs.org/api/events.html#error-events)

## À vous : brancher un lecteur et un journal

Ce fichier réunit trois parties : `startReader` annonce deux emprunts puis signale une ligne illisible, `startLogger` écrit les emprunts dans le journal et les erreurs sur la sortie d'erreur, et la fin du fichier crée le bus et branche les deux. Complétez les cinq trous pour que le programme affiche `journal : Dune`, `journal : Fondation`, puis `erreur : ligne 3 illisible`, au lieu de s'arrêter sur l'erreur. Le module est importé en entier sous le nom `events` : la classe du bus est l'une de ses propriétés.

```fill
file: assets/bus.fill.mjs
solution: assets/bus.mjs
language: javascript
blanks:
  - answers: [emit]
    case: exact
    hint: "Le lecteur annonce : quelle méthode du bus émet un événement ?"
  - answers: [on]
    case: exact
    hint: "Le journal s'inscrit pour être appelé : quelle méthode écoute un nom ?"
  - answers: [error]
    case: exact
    hint: "Le nom de l'événement que startReader émet pour signaler la ligne illisible : il doit être écrit à l'identique."
  - answers: [EventEmitter]
    case: exact
    hint: "La classe du bus, que fournit le module node:events."
  - answers: [Logger]
    case: exact
    hint: "Qui doit être branché avant que le lecteur émette ? Un écouteur inscrit après l'émission ne reçoit rien."
```

Le dernier trou porte le piège de la section précédente : `startReader` émet tout de suite, dans sa boucle. Si `startLogger` venait après, le journal resterait vide, et l'erreur arrêterait le programme.

> 💡 **Remarque.** Un nom d'événement mal tapé ne provoque aucune erreur : `bus.emit("laon", …)` rend simplement `false`, et l'écouteur de `loan` n'est jamais appelé. Dans un vrai programme, on range les noms dans des constantes partagées, ou on les écrit une seule fois, dans le fichier qui branche les modules.

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "Les événements de Node"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Que gagne un module qui émet des événements au lieu d'appeler les autres modules ?"
    answers:
      - "Il s'exécute plus vite"
      - "Il ne connaît plus ceux qui réagissent : on en ajoute un sans modifier son code"
      - "Ses événements sont gardés jusqu'à ce que quelqu'un les lise"
    correct: 2
    explanation: "Le module émet sur le bus sans importer personne. Un événement n'est pas gardé : s'il n'y a pas d'écouteur au moment de emit, il est perdu."
  - prompt: "Un code appelle `bus.emit(\"loan\", …)`, puis `console.log(\"après\")`. Deux écouteurs sont inscrits. Dans quel ordre s'affichent leurs messages et « après » ?"
    answers:
      - "« après » d'abord, puis les deux écouteurs"
      - "Les deux écouteurs, dans leur ordre d'inscription, puis « après »"
      - "Dans un ordre qui change d'une exécution à l'autre"
    correct: 2
    explanation: "emit appelle les écouteurs de façon synchrone, dans l'ordre où ils se sont inscrits, et ne rend la main qu'ensuite."
  - prompt: "Un module émet `error` et personne ne l'écoute. Que se passe-t-il ?"
    answers:
      - "Rien : emit rend false, comme pour tout autre nom"
      - "L'erreur est levée : le programme s'arrête avec le code 1"
      - "Node affiche un avertissement et continue"
    correct: 2
    explanation: "error est le seul nom traité à part : sans écouteur, l'erreur est levée comme un throw. Un écouteur error la transforme en message."
```

## Récap

- Un module qui appelle les autres doit tous les connaître : c'est un **couplage** fort. Avec des **événements**, il annonce, et ceux que ça intéresse écoutent.
- Le bus est un **`EventEmitter`** : **`on(nom, fonction)`** inscrit un **écouteur**, **`emit(nom, données)`** les appelle tous, dans l'ordre d'inscription, tout de suite.
- Un événement émis sans écouteur est **perdu** : on inscrit ceux qui écoutent avant de démarrer ce qui émet.
- **`error`** sans écouteur arrête le programme : un programme qui doit continuer écoute toujours `error`.

Pour assembler des modules par événements sur un vrai cas, un dossier surveillé, une API et des fichiers écrits : le challenge [Un dossier d'arrivée qui enrichit les livres tout seul](https://byte-layers.com/fr/challenges/book-inbox-watcher).

```ack
J'ai compris
```
