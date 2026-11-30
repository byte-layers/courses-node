---
title: "L'environnement Node.js : le REPL, un fichier, process"
description: "Exécuter du JavaScript avec Node.js : le REPL pour essayer une ligne, node fichier.js pour lancer un script, les globales que Node donne à la place de window et document, process.argv pour lire les arguments, process.exit et le code de sortie."
tags:
  - bit
  - nodejs
  - javascript
difficulty: beginner
duration: 15
requires: "0.10.0"
contract:
  goal: "Exécuter du JavaScript avec Node, dans le REPL et depuis un fichier, et connaître ce que Node donne à la place de window."
  level: beginner
  profile: [learner]
  knows: ["JavaScript : variables, fonctions, tableaux, objets", "ouvrir un terminal et y taper une commande", "Node.js 24 installé sur sa machine"]
  subject: ["REPL", "node fichier.js", "globales de Node", "process", "process.argv", "process.exit", "code de sortie"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

**Node.js** exécute du JavaScript hors du navigateur, dans un terminal. Vous saurez essayer une ligne dans le **REPL**, lancer un fichier avec `node`, reconnaître ce que Node donne à la place de `window` et `document`, lire les mots tapés après le nom du script avec `process.argv`, et arrêter un script en signalant une erreur avec `process.exit`.

**Prérequis** : avoir Node.js 24 installé, et savoir ce qu'est un runtime : [Le moteur et l'hôte](https://byte-layers.com/fr/bits/js-engine-runtime) et le lab [JavaScript hors du navigateur](https://byte-layers.com/fr/labs/js-runtimes-lab). Le JavaScript lui-même (variables, fonctions, tableaux) est supposé connu.

# Exécuter du JavaScript dans un terminal

Node.js est un programme comme un autre : on le lance dans un terminal. Il exécute le JavaScript avec **V8**, le moteur de Chrome. Il n'a pas de page à afficher : à la place, il donne au script des **API** pour parler au système (manipuler des fichiers, échanger sur le réseau…).

## Le REPL : essayer une ligne de JavaScript

Tapé seul, sans nom de fichier, `node` ouvre le **REPL** (*Read, Eval, Print, Loop* : lire, évaluer, afficher, recommencer). Chaque ligne que vous tapez est exécutée tout de suite, et sa valeur s'affiche.

```scene
lesson: assets/environment.scene.json
step: repl
```

Le REPL sert à **essayer** : une méthode dont on doute, une expression, la version de Node. Ce que vous y tapez disparaît quand vous le quittez, avec `.exit` ou Ctrl+D (Ctrl+C deux fois marche aussi).

## Lancer un fichier : `node bonjour.js`

Un programme qu'on veut garder s'écrit dans un fichier, un **script**. `node bonjour.js` lit ce fichier, exécute ses lignes de la première à la dernière, puis **s'arrête**.

```scene
lesson: assets/environment.scene.json
step: fichier
```

Le chemin du fichier se donne par rapport au dossier où se trouve le terminal : `node bonjour.js` cherche `bonjour.js` dans le dossier courant. Ce que le script affiche avec `console.log` s'écrit dans le terminal, pas dans une console de navigateur.

## Pas de `window` ni de `document` : `process` à la place

Le langage est le même que dans le navigateur, mais l'**hôte** n'est pas le même. Node garde les globales du langage et des API communes : `console`, `setTimeout`, `fetch`, `JSON`. Il n'a pas celles de la page. Il ajoute les siennes, dont **`process`**.

```scene
lesson: assets/environment.scene.json
step: globales
```

| Dans le navigateur | Dans Node |
|---|---|
| `window`, l'onglet | n'existe pas ; `globalThis` désigne l'objet global partout |
| `document`, la page | n'existe pas : `ReferenceError: document is not defined` |
| rien d'équivalent | `process` : la version (`process.version`), le système (`process.platform`), le dossier courant (`process.cwd()`), les arguments |

Un code qui touche à la page se teste donc dans un navigateur ; un code qui calcule, lit des fichiers ou appelle une API se lance avec Node.

## `process.argv` : lire les mots tapés après le nom du script

Un script devient utile quand on peut lui donner des valeurs au lancement : `node salut.js Léa Martin`. Node range la ligne entière dans **`process.argv`**, un tableau de textes.

```scene
lesson: assets/environment.scene.json
step: argv
```

Les deux premières cases ne vous servent presque jamais : le chemin de `node` et celui du script. Vos arguments commencent à l'indice 2, et ce sont **toujours des textes** : `node calcul.js 5` donne `"5"`, à convertir avec `Number(…)` pour calculer.

À vous : complétez la ligne qui garde seulement les arguments tapés après le nom du script.

```fill
place: stage
text: "const args = process.argv._____(2);"
blanks:
  - answers: ["slice"]
    hint: "La méthode des tableaux qui rend une copie à partir d'un indice : elle commence par « sl »."
```

## `process.exit` : s'arrêter et signaler une erreur

Quand il manque un argument, le script ne peut rien faire d'utile : il explique comment s'en servir, puis s'arrête avec **`process.exit(1)`**. Le nombre est le **code de sortie**, que le système garde après la fin du programme.

```scene
lesson: assets/environment.scene.json
step: exit
```

`0` veut dire « tout s'est bien passé » ; tout autre nombre, une erreur. Le code ne s'affiche pas tout seul : `echo $?` le montre dans le terminal (sous Windows, dans Git Bash). Il compte quand des programmes se suivent : une suite de commandes reliées par `&&`, un script npm ou une intégration continue s'arrête au premier programme qui rend autre chose que `0`.

Voici `salut.js` en entier, avec sa vérification des arguments :

```javascript
const args = process.argv.slice(2);

if (args.length < 2) {
  console.error("Usage : node salut.js <prénom> <nom>");
  process.exit(1);
}

console.log("Bonjour " + args[0] + " " + args[1] + " !");
```

`console.error` écrit le message sur la **sortie d'erreur**, à part des résultats affichés par `console.log` : à l'écran, les deux se mélangent, mais un programme qui lit vos résultats peut les séparer.

> ⚖️ **`process.exit` coupe net.** Le programme s'arrête à cette ligne : une écriture de fichier ou un `fetch` encore en cours est perdu. Quand il reste du travail à finir, on écrit plutôt **`process.exitCode = 1`** : Node termine ce qui est en cours, puis s'arrête avec ce code.

> 📖 [Le REPL (doc Node.js)](https://nodejs.org/docs/latest-v24.x/api/repl.html) · [`process.argv`](https://nodejs.org/docs/latest-v24.x/api/process.html#processargv) · [`process.exit`](https://nodejs.org/docs/latest-v24.x/api/process.html#processexitcode) · [Les globales de Node](https://nodejs.org/docs/latest-v24.x/api/globals.html)

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "L'environnement Node.js"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Vous lancez `node prix.js 12`. Que vaut `process.argv[2]` ?"
    answers:
      - "Le nombre 12"
      - "Le texte \"12\""
      - "Le chemin du script"
    correct: 2
    explanation: "Les arguments arrivent toujours sous forme de texte, à partir de l'indice 2 : les cases 0 et 1 sont les chemins de node et du script. Pour calculer, on convertit avec Number(process.argv[2])."
  - prompt: "Un script lancé avec Node contient `document.querySelector(\"h1\")`. Que se passe-t-il ?"
    answers:
      - "Il renvoie null, faute de titre"
      - "Il échoue : document is not defined, Node n'a pas de page"
      - "Node ouvre un navigateur pour exécuter la ligne"
    correct: 2
    explanation: "document vient du navigateur, qui représente la page affichée. Node n'a pas de page : la variable n'existe pas, d'où une ReferenceError."
  - prompt: "Pourquoi un script qui détecte une erreur appelle-t-il `process.exit(1)` plutôt que de simplement s'arrêter ?"
    answers:
      - "Pour que Node libère la mémoire plus vite"
      - "Pour rendre un code de sortie différent de 0 : le programme qui l'a lancé sait qu'il a échoué"
      - "Parce qu'un script Node ne s'arrête jamais seul"
    correct: 2
    explanation: "Un script qui arrive au bout rend le code 0, le succès. process.exit(1) rend 1 : un script npm ou une suite de commandes voit l'échec et s'arrête."
```

## Récap

- **`node`** seul ouvre le **REPL**, pour essayer une ligne ; **`node fichier.js`** exécute un script du début à la fin, puis s'arrête.
- Node = le moteur **V8** + les **API de Node** : pas de `window` ni de `document`, mais `console`, `fetch`, `setTimeout` et **`process`**.
- **`process.argv`** contient les mots de la ligne de commande ; vos arguments commencent à l'indice 2, avec **`slice(2)`**, et ce sont des textes.
- **`process.exit(1)`** arrête le script avec un **code de sortie** d'erreur ; `0` veut dire succès, et `echo $?` le montre.

Pour découper un script en plusieurs fichiers : [Les modules : import, export et le CommonJS](https://byte-layers.com/fr/bits/node-modules). Pour pratiquer sur votre machine : le lab [Premiers scripts avec Node.js](https://byte-layers.com/fr/labs/node-first-steps-lab).

```ack
J'ai compris
```
