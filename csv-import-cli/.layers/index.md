---
title: "Un outil en ligne de commande, à la main : fusionner des exports CSV"
description: "Lab débutant : trois bibliothèques envoient leurs emprunts en CSV, chacune à sa façon (séparateur, dates, BOM, doublons). Vous écrivez avec Node seul un outil qui les fusionne en un JSON propre à importer : arguments avec util.parseArgs, lecture des CSV, dates remises au même format, doublons retirés, tri, rapport sur stderr et codes de sortie."
tags:
  - lab
  - nodejs
  - cli
  - csv
difficulty: beginner
duration: 120
introTitle: "Le lab"
requires: "0.9.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Écrire à la main un outil en ligne de commande qui nettoie et fusionne des exports CSV en un JSON prêt à importer."
  goal_verbs: [implement, run, observe, debug]
  level: beginner
  profile: [learner]
  knows: ["lancer un script avec node", "les modules ES (import)", "lire un fichier avec node:fs", "les tableaux, les objets, les fonctions fléchées", "JSON.stringify"]
  subject: ["outil en ligne de commande", "util.parseArgs", "sortie standard et sortie d'erreur", "code de sortie", "format CSV : séparateur, BOM, fins de ligne", "normaliser des dates", "dédoublonner", "trier"]
  scaffold: from-scratch
  scaffold_reason: "Le but est de sentir ce qu'un outil en ligne de commande doit gérer quand on n'a que Node : rien n'est fourni que les données. Les exports CSV sont donnés, avec leurs pièges réels, parce que les fabriquer n'est pas le sujet. Le fichier grandit d'étape en étape ; chaque étape donne un squelette avec les mots-clés à chercher, puis une solution complète en recours."
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Trois bibliothèques d'un même réseau changent de logiciel de prêt. Le nouveau logiciel importe les emprunts en cours depuis **un seul fichier JSON**, dans un format précis. Chaque bibliothèque vous envoie son export, en CSV, tiré de son ancien logiciel : l'une sépare les champs par des virgules, l'autre par des points-virgules et écrit les dates à la française, la troisième date chaque emprunt à la seconde près. Certains emprunts apparaissent deux fois, certaines lignes sont cassées.

Dans ce lab, vous écrivez avec **Node seul**, sans aucune dépendance, l'outil en ligne de commande qui prépare ce fichier : il lit les trois exports, remet chaque emprunt au même format, retire les doublons, trie, écrit le JSON sur la sortie standard et le rapport de ce qu'il a fait sur la sortie d'erreur, puis rend un code de sortie qui dit si tout s'est bien passé.

**Niveau** : débutant sur les outils en ligne de commande. **Ce qu'il faut savoir** : lancer un script avec `node`, écrire des fonctions et manipuler des tableaux et des objets en JavaScript, lire un fichier avec `node:fs` ([Lire et écrire des fichiers, les chemins](https://byte-layers.com/fr/bits/node-fs-paths)). Ce que sont les arguments, stdout, stderr et le code de sortie est expliqué à son premier usage ; le bit [Anatomie d'un outil en ligne de commande](https://byte-layers.com/fr/bits/cli-anatomy) le montre en schémas.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | créer les trois exports, puis écrire le début de l'outil : ses arguments, son aide, ses erreurs d'usage | support, puis objectif |
| 02 | lire un CSV : BOM, fins de ligne, séparateur, noms de colonnes, lignes cassées | objectif |
| 03 | remettre les dates au même format, retirer les doublons, trier | objectif |
| 04 | le rapport sur la sortie d'erreur et les codes de sortie, moins guidé | objectif |

Chaque partie objectif vous donne un squelette avec des `TODO`, le mot-clé de Node à chercher et un lien vers sa documentation, un indice, un bouton de vérification, puis la solution en recours. **Ce qui est nouveau est guidé, ce qui se répète est à vous** : l'étape 04 ne donne plus de squelette.

**Ce qu'il faut** : **Node.js 24** (LTS), un terminal et un éditeur de code, par exemple VS Code. **Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.

Tous vos fichiers vivent dans **`~/byte-layers/node/csv-import`** : l'outil `import.mjs` et les exports dans `data/`. La dernière étape dit comment tout supprimer.

> 💡 **Remarque.** Les boutons de vérification fonctionnent quand ce contenu est ouvert dans VS Code avec l'extension byte_layers : la page [Comment ça marche](https://byte-layers.com/fr/comment-ca-marche) explique comment l'installer. Ils lancent votre outil avec Node et comparent sa sortie à ce qui est attendu.
