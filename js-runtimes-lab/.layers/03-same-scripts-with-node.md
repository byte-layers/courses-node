---
title: "03 - Les mêmes scripts avec Node.js"
description: "Lancer bonjour.js avec la commande node, provoquer l'erreur de page.js, faire marcher machine.js, et ranger ce qui marche partout et ce qui dépend de l'hôte"
---

Les trois scripts de l'étape 01 sont toujours dans `~/byte-layers/node/runtimes`. Cette fois, pas de navigateur : c'est Node.js qui les exécute, dans le terminal. Rien ne change dans les fichiers.

## 03.1 - Lancer bonjour.js avec Node.js

<!-- goal: run, observe -->

La commande `node`, suivie du chemin d'un fichier, lance Node.js sur ce fichier :

```exec
node ~/byte-layers/node/runtimes/bonjour.js
```

Les messages s'affichent dans le terminal, au lieu de la console du navigateur :

```text
Bonjour depuis JavaScript !
3 livres : Dune, Fondation, Hypérion
Open Library : Dune 1965
```

Les mêmes lignes que dans le navigateur : le **langage** (le tableau, sa longueur, `join`) est compris par le moteur de Node.js, et `console` comme `fetch` existent aussi ici. Le dernier message arrive après un court délai : Node.js attend la réponse d'Open Library avant de s'arrêter, puis rend la main au terminal.

```acknowledge
bonjour.js affiche ses trois lignes dans le terminal
```

## 03.2 - 🧪 Expérience : page.js avec Node.js

<!-- goal: observe -->

Le deuxième script parle à la page. Il n'y a pas de page dans un terminal : prévoyez ce qui va se passer, puis tapez la commande vous-même. Ce bloc n'a pas de bouton ▶, parce qu'il échoue exprès :

```bash
node ~/byte-layers/node/runtimes/page.js
```

Node.js s'arrête dès la deuxième ligne du script :

```text
/Users/vous/byte-layers/node/runtimes/page.js:2
console.log("Titre de la page :", document.title);
                                  ^

ReferenceError: document is not defined
    at Object.<anonymous> (/Users/vous/byte-layers/node/runtimes/page.js:2:35)
    …

Node.js v24.22.3
```

Lisez-la de haut en bas : le fichier et la ligne (`page.js:2`), la ligne fautive, un `^` sous le mot qui pose problème, puis l'erreur, **`ReferenceError: document is not defined`**. C'est l'erreur de `machine.js` dans le navigateur, à l'envers : `document` est une API du navigateur, et Node.js ne la fournit pas.

Les lignes en `at …` (la **pile d'appels**) disent par où le programme est passé ; ici, elles ne servent pas. Le chemin commence par votre dossier personnel, à la place de `/Users/vous`.

```quiz
title: "page.js avec Node.js"
tracksProgress: false
showNotice: false
questions:
  - prompt: "Pourquoi page.js casse-t-il avec Node.js alors qu'il marchait dans le navigateur ?"
    answers:
      - "Parce que Node.js ne comprend pas console.log"
      - "Parce que document est fourni par le navigateur, pas par Node.js"
      - "Parce que le fichier a été modifié"
    correct: 2
    explanation: "Le fichier n'a pas changé. document est une API que le navigateur prête aux scripts : sous Node.js, ce nom ne désigne rien, d'où la ReferenceError."
```

## 03.3 - Lancer machine.js avec Node.js

<!-- goal: run, observe -->

Le troisième script cassait dans le navigateur. Lancez-le avec Node.js :

```exec
node ~/byte-layers/node/runtimes/machine.js
```

Cette fois, le script va jusqu'au bout et affiche ses deux lignes :

```text
Version de Node.js : v24.22.3
Système : darwin
```

`process` est une **API de Node.js** : elle décrit le programme en cours, sa version, le système sur lequel il tourne (`darwin` pour macOS, `linux` pour Linux). Le navigateur ne la fournit pas, Node.js oui.

```acknowledge
machine.js affiche la version de Node.js et le système
```

## 03.4 - Ce qui marche partout, ce qui dépend de l'hôte

Les trois scripts n'ont pas changé ; seul l'hôte a changé. Voici le bilan des deux étapes :

| Script | Ce qu'il utilise | Navigateur | Node.js |
|---|---|---|---|
| `bonjour.js` | le langage, `console`, `fetch` | marche | marche |
| `page.js` | `document`, `window` | marche | `ReferenceError` |
| `machine.js` | `process` | `ReferenceError` | marche |

Le langage suit le moteur, partout. `console` et `fetch` existent dans les deux hôtes, chacun fournissant les siens sous le même nom. Le reste dépend de l'hôte : la page dans le navigateur, le programme et le système dans Node.js.

```quiz
title: "Ce qui marche partout"
tracksProgress: false
showNotice: false
questions:
  - prompt: "Un script écrit `const total = 2 + 3; console.log(total);`. Où marche-t-il ?"
    answers:
      - "Seulement dans le navigateur"
      - "Seulement avec Node.js"
      - "Dans les deux : le langage et console existent partout"
    correct: 3
    explanation: "Une addition, une variable, console.log : rien qui dépende de l'hôte. Le script affiche 5 dans la console du navigateur comme dans le terminal."
  - prompt: "Un script lit `window.innerWidth`. Que se passe-t-il avec Node.js ?"
    answers:
      - "Il affiche la largeur du terminal"
      - "ReferenceError : window n'existe que dans le navigateur"
      - "Il affiche 0"
    correct: 2
    explanation: "window est la fenêtre du navigateur, une API qu'il fournit. Node.js n'a pas de fenêtre : le nom est inconnu."
```

> 📖 [Lancer un script avec Node.js (nodejs.org)](https://nodejs.org/en/learn/command-line/run-nodejs-scripts-from-the-command-line) · [L'objet process (nodejs.org)](https://nodejs.org/api/process.html#processversion)
