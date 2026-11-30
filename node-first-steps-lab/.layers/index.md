---
title: "Premiers scripts avec Node.js"
description: "Lab débutant, dans ~/byte-layers/node/first-steps : un premier script qui décrit la machine, un script qui lit ses arguments avec process.argv, la conversion d'un CSV d'emprunts en JSON avec node:fs et import.meta.dirname, une API publique interrogée avec fetch puis filtrée, des scripts npm pour tout lancer, et le même convertisseur réécrit en TypeScript, lancé par Node et vérifié par tsc."
tags:
  - lab
  - nodejs
  - javascript
difficulty: beginner
duration: 120
introTitle: "Présentation"
requires: "0.13.0"
options:
  allowManualProgress: true
  autoCompleteOnNext: unverifiable
contract:
  goal: "Écrire ses premiers scripts Node : lire des arguments, convertir un CSV en JSON, interroger une API, et les lancer par npm."
  goal_verbs: [create, implement, run, observe]
  level: beginner
  profile: [learner]
  knows: ["JavaScript : variables, fonctions, tableaux, objets, boucles", "ouvrir un terminal, cd, lancer une commande", "Node.js 24 installé (node --version répond)", "ce qu'est un fichier CSV et un fichier JSON"]
  subject: ["node fichier.js", "npm init", "\"type\": \"module\"", "process.argv", "process.exit", "code de sortie", "node:fs", "readFileSync, writeFileSync", "import.meta.dirname", "path.join", "JSON.stringify", "fetch", "await au niveau du module", "reponse.ok", "filter", "scripts npm", "npm run", "TypeScript lancé par Node", "tsc --noEmit"]
  scaffold: from-scratch
  scaffold_reason: "Le lab fait écrire ses premiers scripts : partir d'un dossier vide fait partie de l'objectif (npm init, le premier fichier). Chaque script est court et écrit par l'apprenant, guidé par des critères, un indice et une solution ; seuls les fichiers de données et la commande d'installation de TypeScript sont donnés, parce qu'ils ne sont pas le sujet."
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Node.js exécute du JavaScript sur votre machine : il lit vos fichiers, parle au réseau, s'utilise dans un terminal. Dans ce lab, vous écrivez vos premiers scripts, chacun utile à une petite bibliothèque de quartier : un script qui décrit la machine, un script qui salue la personne nommée dans la commande, un convertisseur qui transforme la liste des emprunts, un fichier CSV, en fichier JSON, et un script qui interroge une API publique pour lister des tâches à faire. Vous les lancerez ensuite par **npm**, puis vous réécrirez le convertisseur en **TypeScript**, lancé directement par Node.js 24 (LTS).

**Niveau** : débutant. **Prérequis** : le JavaScript de base (variables, fonctions, tableaux, objets, boucles), un terminal, et Node.js 24 installé. Si `node --version` ne répond pas, le lab [Le même script dans le navigateur et avec Node.js](https://byte-layers.com/fr/labs/js-runtimes-lab) l'installe avec nvm. Les bits [L'environnement Node.js](https://byte-layers.com/fr/bits/node-environment), [Les modules](https://byte-layers.com/fr/bits/node-modules) et [Lire et écrire des fichiers avec Node](https://byte-layers.com/fr/bits/node-fs-paths) expliquent ce que vous allez écrire ; ils ne sont pas obligatoires avant le lab.

## Comment ça se passe

| Étape | Ce que vous faites |
|---|---|
| 01 | créer le projet avec npm, écrire `bonjour.js` et le lancer |
| 02 | lire les arguments de la commande avec `process.argv`, et refuser une commande incomplète |
| 03 | convertir `emprunts.csv` en `emprunts.json`, avec un chemin qui marche d'où qu'on lance le script |
| 04 | interroger l'API publique JSONPlaceholder avec `fetch`, et filtrer sa réponse |
| 05 | lancer les scripts par `npm run`, avec un argument |
| 06 | réécrire le convertisseur en TypeScript, le lancer avec Node, le vérifier avec `tsc` |
| 07 | supprimer le dossier du lab |

Chaque partie **🚧 À écrire** donne ce que le script doit faire, un lien 📖 vers la documentation officielle, un indice, une vérification et une solution. Essayez avant d'ouvrir l'indice, puis la solution. Les sections **support** donnent une commande ou un fichier tout prêt ; les sections **objectif** sont celles où vous écrivez. Les sections **🧪 expérience** vous font provoquer une erreur exprès, pour la reconnaître.

## Ce qu'il faut

- **Node.js 24** et npm, qui s'installe avec lui.
- Un **terminal** et un éditeur de code (VS Code, par exemple).
- Une connexion à Internet : npm télécharge des paquets à l'étape 06, et l'étape 04 interroge une API publique.

Tous les fichiers du lab vivent dans **`~/byte-layers/node/first-steps`** ; l'étape 07 supprime ce dossier.

> ⚠️ **Sous Windows.** Les commandes sont écrites pour bash (macOS, Linux, ou Git Bash sous Windows). Les scripts JavaScript eux-mêmes marchent partout. Ce lab n'a pas été rejoué sous Windows.

> 💡 **Remarque.** Les boutons ▶ et les vérifications fonctionnent quand ce contenu est ouvert dans VS Code avec l'extension byte_layers : la page [Comment ça marche](https://byte-layers.com/fr/comment-ca-marche) explique comment l'installer. Les vérifications lancent vos scripts et lisent ce qu'ils écrivent.
