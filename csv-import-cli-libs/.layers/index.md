---
title: "Le même outil avec commander et csv-parse"
description: "Lab débutant : un outil écrit avec Node seul fusionne des exports CSV d'emprunts en un JSON. Vous le réécrivez avec deux bibliothèques npm, commander pour les arguments et csv-parse pour les fichiers, puis vous comparez ce que vous gagnez (une ligne lue en plus, une aide écrite seule) et ce que vous payez (des dépendances, des messages en anglais)."
tags:
  - lab
  - nodejs
  - cli
  - npm
  - csv
difficulty: beginner
duration: 60
introTitle: "Le lab"
requires: "0.9.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Réécrire le même outil avec des bibliothèques dédiées et comparer ce qu'on gagne et ce qu'on paie."
  goal_verbs: [install, implement, run, observe]
  level: beginner
  profile: [learner]
  knows: ["lancer un script avec node", "les modules ES (import et export)", "npm et package.json", "les options, stdout, stderr et le code de sortie d'un outil en ligne de commande"]
  subject: ["npm install", "dépendance et dépendance transitive", "commander : argument, option, choices, default", "csv-parse : bom, delimiter, columns, trim, info", "comparer une version à la main et une version avec bibliothèques"]
  scaffold: reference-then-yours
  scaffold_reason: "Le sujet est la comparaison : il faut une version à la main complète et juste pour la mettre en face. Elle est donnée, lancée et lue d'abord ; vous réécrivez ensuite les deux morceaux que les bibliothèques remplacent, les arguments puis la lecture des CSV, sans toucher au reste (dates, doublons, tri), partagé dans loans.mjs."
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Trois bibliothèques d'un même réseau changent de logiciel de prêt, et le nouveau logiciel importe les emprunts en cours depuis un seul fichier JSON. Un outil en ligne de commande, écrit avec Node seul, prépare déjà ce fichier à partir des trois exports CSV : il lit ses options avec `util.parseArgs`, découpe les CSV à la main, remet les dates au même format, retire les doublons, trie, et rend un code de sortie. Il a un défaut connu : il rejette une ligne valable, un titre qui contient une virgule.

Dans ce lab, vous réécrivez cet outil avec deux bibliothèques npm : **commander** pour les arguments, **csv-parse** pour la lecture des fichiers. Puis vous mettez les deux versions côte à côte : nombre de lignes, lignes importées, messages, poids de `node_modules`.

**Niveau** : débutant sur les bibliothèques d'outils en ligne de commande. **Ce qu'il faut savoir** : lancer un script avec `node`, `import` et `export`, installer un paquet avec npm ([npm et les paquets](https://byte-layers.com/fr/bits/npm-packages)), et ce que sont les options, stdout, stderr et le code de sortie ([Anatomie d'un outil en ligne de commande](https://byte-layers.com/fr/bits/cli-anatomy)). Le bit [Les bibliothèques d'un outil en ligne de commande](https://byte-layers.com/fr/bits/cli-libraries) présente commander, csv-parse et leurs concurrents.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | créer les exports et la version à la main, la lancer, la lire | support |
| 02 | créer le projet npm et installer les deux bibliothèques | objectif |
| 03 | réécrire les arguments avec commander | objectif |
| 04 | réécrire la lecture des CSV avec csv-parse | objectif |
| 05 | comparer les deux versions | objectif |

Chaque partie objectif vous donne ce qu'il faut écrire, le mot-clé de la bibliothèque à chercher et un lien vers sa documentation, un indice, un bouton de vérification, puis la solution en recours.

**Ce qu'il faut** : **Node.js 24** (LTS), avec npm, un terminal, un éditeur de code, par exemple VS Code, et un accès à Internet pour `npm install`. **Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.

Tous vos fichiers vivent dans **`~/byte-layers/node/csv-import-libs`** : la version à la main `import-main.mjs`, le module partagé `loans.mjs`, votre version `import.mjs` et les exports dans `data/`. La dernière étape dit comment tout supprimer.

> 💡 **Remarque.** Les boutons de vérification fonctionnent quand ce contenu est ouvert dans VS Code avec l'extension byte_layers : la page [Comment ça marche](https://byte-layers.com/fr/comment-ca-marche) explique comment l'installer. Ils lancent votre outil avec Node et comparent sa sortie à ce qui est attendu.
