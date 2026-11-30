---
title: "Un site d'emprunts avec Express"
description: "Lab : construire avec Express 5 le petit site d'emprunts d'une bibliothèque. Les emprunts rangés dans un fichier JSON ou dans une base SQLite (node:sqlite), au choix ; la liste en page EJS sur /emprunts et en JSON sur /emprunts.json, côte à côte ; un formulaire d'ajout enregistré, suivi d'une redirection ; une page par emprunt, une page 404 et un journal des requêtes."
tags:
  - lab
  - nodejs
  - express
  - ejs
difficulty: intermediate
duration: 120
introTitle: "Le lab"
requires: "0.13.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Construire avec Express un petit site qui affiche des données en HTML et en JSON et enregistre un formulaire."
  goal_verbs: [create, implement, run, observe]
  level: intermediate
  profile: [learner, professional]
  knows: ["écrire et lancer un script Node.js", "import et export des modules ES", "async et await", "installer un paquet avec npm", "HTML : un tableau, un lien, un formulaire", "les outils de développement du navigateur", "curl dans un terminal"]
  subject: ["créer un projet Express 5", "routes et paramètres", "middlewares : express.static, express.urlencoded, un journal", "vues EJS", "une même liste en HTML et en JSON", "formulaire et validation", "redirection après POST", "page 404", "un module de stockage : fichier JSON ou node:sqlite"]
  scaffold: from-scratch
  scaffold_reason: "Créer le projet et écrire l'application Express font partie de l'objectif : l'apprenant part d'un dossier vide. Les données de départ, la feuille de style et le formulaire HTML sont fournis, parce que ce ne sont pas le sujet ; le module de stockage est guidé pour le chemin fichier JSON et renvoie à la stack bases de données pour le chemin SQLite."
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Une bibliothèque de quartier note encore ses **emprunts** sur un cahier : quel livre, quel lecteur, quelle date de retour. Elle veut un petit site : la liste des emprunts en cours, une page par emprunt, et un formulaire pour en ajouter un. Elle veut aussi les mêmes données en **JSON**, pour une application de rappel que quelqu'un écrira plus tard. Dans ce lab, vous construisez ce site avec **Express 5**, le framework web le plus utilisé de Node.js, et **EJS** pour les pages.

Vous partez d'un dossier vide. Les emprunts sont rangés au choix dans un **fichier JSON** ou dans une base **SQLite**, avec le module `node:sqlite` livré avec Node.js : l'étape 02 écrit les deux chemins, et le reste du lab ne voit pas la différence.

| Étape | Ce que vous faites |
|---|---|
| 01 | Créer le projet Express et une première route |
| 02 | Le module de stockage des emprunts : fichier JSON (chemin A) ou SQLite (chemin B) |
| 03 | La liste en page EJS sur `/emprunts` et en JSON sur `/emprunts.json`, côte à côte |
| 04 | Le formulaire d'ajout : validation, enregistrement, redirection après le `POST` |
| 05 | Une page par emprunt, une page 404, un journal des requêtes ; moins guidé. Le bilan face à `node:http` |

**Prérequis** : [Express : routes, middlewares, vues et formulaires](https://byte-layers.com/fr/bits/express-basics), pour les notions que le lab met en œuvre, et [Les modules : import et export](https://byte-layers.com/fr/bits/node-modules). Le lab suit les [premiers pas avec Node.js](https://byte-layers.com/fr/stacks/node-first-steps). Pour le chemin SQLite, la stack [Node.js et les bases de données](https://byte-layers.com/fr/stacks/node-databases) est **conseillée**, en particulier [SQLite avec node:sqlite](https://byte-layers.com/fr/bits/node-sqlite) et [Les requêtes paramétrées](https://byte-layers.com/fr/bits/sql-parameters) ; le chemin fichier JSON n'en demande rien.

**Ce qu'il faut** :

- **Node.js 24 (LTS)** et npm, livré avec lui ; `node --version` doit afficher `v24` ou plus ;
- un terminal pour le serveur, un autre pour les commandes, et `curl` ;
- un navigateur et ses **outils de développement** (F12, ou Cmd+Option+I sur macOS), onglet **Réseau** ;
- un éditeur de code, par exemple VS Code.

Le projet vit dans `~/byte-layers/node/express-web`, le site écoute sur le port **3044**. Pour tout effacer à la fin : arrêtez le serveur (Ctrl+C) puis supprimez le dossier ; l'étape 05 le rappelle.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git : les blocs du lab sont écrits pour un shell bash.
