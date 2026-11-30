---
title: "Un serveur HTTP à la main"
description: "Lab : écrire avec le seul module node:http le serveur d'une petite bibliothèque. Une page d'accueil, la liste des livres en HTML ou en JSON selon la route et l'en-tête Accept, un POST qui enregistre un livre dans un fichier JSON, puis les fichiers statiques. Et constater tout ce qu'il faut écrire soi-même."
tags:
  - lab
  - nodejs
  - http
  - server
difficulty: intermediate
duration: 90
introTitle: "Le lab"
requires: "0.13.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Écrire à la main un serveur HTTP qui renvoie une page HTML ou du JSON selon la requête, et enregistre ce qu'on lui envoie."
  goal_verbs: [implement, run, observe]
  level: intermediate
  profile: [learner, professional]
  knows: ["écrire et lancer un script Node.js", "import des modules ES", "async et await", "lire et écrire un fichier avec node:fs/promises", "JSON.parse et JSON.stringify", "curl dans un terminal", "les outils de développement du navigateur"]
  subject: ["createServer, req, res", "routes écrites à la main", "Content-Type", "négociation par l'en-tête Accept", "new URL et searchParams", "lire un corps de requête par morceaux", "statuts 200, 201, 400, 404", "échapper le HTML", "fichiers statiques", "node --watch"]
  scaffold: from-scratch
  scaffold_reason: "Le serveur est l'objet du lab : l'apprenant l'écrit depuis un fichier vide, partie par partie, guidé sur ce qui est nouveau. Les données de départ, la feuille de style et la fonction qui échappe le HTML sont fournies : ce ne sont pas le sujet, mais le serveur en a besoin."
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Une petite bibliothèque veut publier la liste de ses livres : une **page web** pour les lecteurs, et les mêmes données en **JSON** pour une application qui les réutilisera. Elle veut aussi pouvoir **ajouter un livre** en envoyant une requête. Dans ce lab, vous écrivez ce serveur avec le seul module **`node:http`**, livré avec Node.js, sans aucun paquet à installer.

Le but n'est pas seulement que le serveur marche : c'est de **voir tout ce qu'il faut écrire soi-même** quand on n'a que l'API de Node. Chaque route, chaque en-tête, chaque statut, la lecture du corps d'une requête et l'envoi d'un fichier CSS : tout passe par votre code. La dernière étape en fait le bilan.

| Étape | Ce que vous faites |
|---|---|
| 01 | Un premier serveur : une page d'accueil, et 404 pour le reste |
| 02 | La liste des livres en HTML ou en JSON, selon la route et l'en-tête `Accept` ; un filtre par auteur |
| 03 | Un `POST` qui enregistre un livre dans le fichier, avec ses erreurs 400 |
| 04 | Les fichiers statiques (une feuille de style), moins guidé ; le bilan de ce que vous avez écrit |

**Prérequis** : [Un serveur HTTP avec l'API de Node](https://byte-layers.com/fr/bits/node-http-server), pour `createServer`, `req`, `res` et le corps par morceaux, et [Les fichiers et les chemins](https://byte-layers.com/fr/bits/node-fs-paths), pour `readFile`, `writeFile` et `import.meta.dirname`. Le lab suit les [premiers pas avec Node.js](https://byte-layers.com/fr/stacks/node-first-steps). Pour y enregistrer les livres dans une vraie base plutôt que dans un fichier, voyez [Node.js et les bases de données](https://byte-layers.com/fr/stacks/node-databases) : c'est conseillé, pas nécessaire ici.

**Ce qu'il faut** :

- **Node.js 24 (LTS)** ; `node --version` doit afficher `v24` ou plus ;
- un terminal pour le serveur, un autre pour les commandes, et `curl` (livré avec macOS, Linux et Windows 10 et plus) ;
- un navigateur et ses **outils de développement** (F12, ou Cmd+Option+I sur macOS), onglet **Réseau** ;
- un éditeur de code, par exemple VS Code.

Le projet vit dans `~/byte-layers/node/http`, le serveur écoute sur le port **3043**. Pour tout effacer à la fin : arrêtez le serveur (Ctrl+C) puis supprimez le dossier ; l'étape 04 le rappelle.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git : les blocs du lab sont écrits pour un shell bash.
