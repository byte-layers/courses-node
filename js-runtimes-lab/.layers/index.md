---
title: "Le même script dans le navigateur et avec Node.js"
description: "Lab découverte, dans ~/byte-layers/node/runtimes : trois petits scripts lancés dans la console du navigateur, puis installés et lancés avec Node.js. Ce qui marche partout (le langage, console, fetch), ce qui casse (document, window d'un côté, process de l'autre), puis gérer ses versions de Node.js avec nvm, les versions LTS et le fichier .nvmrc."
tags:
  - lab
  - javascript
  - nodejs
difficulty: beginner
duration: 60
introTitle: "Présentation"
requires: "0.13.0"
options:
  allowManualProgress: true
  autoCompleteOnNext: unverifiable
contract:
  goal: "Lancer le même script dans le navigateur puis avec Node, constater ce qui marche partout et ce qui casse, et gérer sa version de Node."
  goal_verbs: [install, run, observe]
  level: discovery
  profile: [learner]
  knows: ["ouvrir un terminal et y taper une commande", "ouvrir un fichier dans un navigateur", "avoir déjà vu un peu de JavaScript"]
  subject: ["console du navigateur", "Node.js", "la commande node", "ReferenceError", "nvm", "version LTS", ".nvmrc"]
  scaffold: from-scratch
  scaffold_reason: "Le public découvre Node.js : l'installer et le lancer fait partie de l'objectif. Les trois scripts sont donnés tout écrits, parce que le lab ne fait pas écrire du code mais observer où il tourne ; chaque fichier est court et expliqué."
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Le JavaScript tourne dans le navigateur, et aussi sur votre machine, avec **Node.js**. Dans ce lab, vous le constatez vous-même : trois petits scripts, lancés d'abord dans la console d'un navigateur, puis avec Node.js, que vous installez au passage. Vous verrez ce qui marche des deux côtés, ce qui casse d'un côté ou de l'autre, et vous apprendrez à choisir la version de Node.js qu'utilise un projet.

**Niveau** : découverte. **Prérequis** : savoir ouvrir un **terminal** (la fenêtre où l'on tape des commandes) et y taper une commande, ouvrir un fichier dans un navigateur, et avoir déjà vu un peu de JavaScript. Le bit [Le moteur JavaScript et son hôte](https://byte-layers.com/fr/bits/js-engine-runtime) explique ce que vous allez constater ; il n'est pas obligatoire avant le lab.

## Comment ça se passe

| Étape | Ce que vous faites |
|---|---|
| 01 | créer trois scripts et une page, les ouvrir dans le navigateur, lire sa console |
| 02 | installer nvm, puis Node.js 24 avec lui |
| 03 | lancer les mêmes scripts avec Node.js : ce qui marche, ce qui casse |
| 04 | installer une deuxième version de Node.js, et fixer celle du projet avec `.nvmrc` |
| 05 | supprimer le dossier du lab |

Les scripts sont donnés tout écrits, et leurs blocs ont un bouton ▶ qui les lance pour vous : le but n'est pas d'écrire du code, mais d'observer où il tourne. Les installations (**🚧 À taper**), vous les tapez vous-même, et un seul fichier est à écrire, à l'étape 04 : le `.nvmrc`, une ligne. Chacune a un bouton de vérification, et une solution en recours. Les sections **🧪 expérience** vous font provoquer une erreur exprès, pour la lire.

## Ce qu'il faut

- Un **navigateur** : Chrome, Edge, Firefox ou Safari.
- Un **terminal** : celui de VS Code, Terminal sous macOS, celui de votre distribution sous Linux.
- Une connexion à Internet : l'étape 02 télécharge nvm et Node.js, et un script interroge une API publique.
- **Sous macOS**, les outils en ligne de commande de Xcode, dont nvm a besoin : si la commande `git --version` propose de les installer, acceptez.

Tous les fichiers du lab vivent dans **`~/byte-layers/node/runtimes`** ; l'étape 05 supprime ce dossier. nvm et Node.js s'installent dans `~/.nvm` et restent après le lab : les autres cours Node.js s'en servent.

> ⚠️ **Sous Windows.** nvm ne fonctionne pas dans Git Bash. Il existe un projet distinct, **nvm-windows**, aux commandes proches (`nvm install 24`, `nvm use 24`), et **fnm**, qui fonctionne partout et lit aussi le fichier `.nvmrc`. Ce lab n'a pas été rejoué sous Windows : les étapes 01 et 03 s'y appliquent telles quelles, les étapes 02 et 04 demandent l'un de ces outils.

> 💡 **Remarque.** Les boutons de vérification fonctionnent quand ce contenu est ouvert dans VS Code avec l'extension byte_layers : la page [Comment ça marche](https://byte-layers.com/fr/comment-ca-marche) explique comment l'installer. Ils relisent vos fichiers et interrogent nvm et Node.js. Ce que montre le navigateur, c'est vous qui le regardez.
