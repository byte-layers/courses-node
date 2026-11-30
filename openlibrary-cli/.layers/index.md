---
title: "Enrichir une liste de livres avec l'API d'Open Library"
description: "Lab débutant : une liste de livres, titre et auteur, doit être complétée avant d'être importée par une application : identifiant de l'œuvre, année de première publication, ISBN. Vous écrivez avec Node seul un outil qui interroge l'API de recherche d'Open Library poliment : un User-Agent qui vous identifie, une requête à la fois avec une pause, un cache sur le disque, et les livres introuvables ou les erreurs traités sans tout arrêter."
tags:
  - lab
  - nodejs
  - cli
  - api
  - fetch
difficulty: beginner
duration: 90
introTitle: "Le lab"
requires: "0.13.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Enrichir une liste de livres avec une API publique, poliment : une requête à la fois, un cache, les cas vides."
  goal_verbs: [implement, connect, run, observe]
  level: beginner
  profile: [learner]
  knows: ["lancer un script avec node", "les modules ES (import)", "lire et écrire un fichier avec node:fs", "async et await", "les tableaux et les objets, JSON.stringify"]
  subject: ["API HTTP publique", "fetch", "URLSearchParams", "en-tête User-Agent", "limite de débit", "requêtes une à une, pause", "délai maximal (AbortSignal.timeout)", "cache sur le disque", "résultat vide", "erreur HTTP et erreur réseau", "code de sortie"]
  scaffold: from-scratch
  scaffold_reason: "Le but est d'écrire soi-même chaque geste de politesse envers une API publique, et de voir pourquoi il compte. Seules la liste de livres et une copie locale de l'API sont données : la copie rejoue des réponses enregistrées sur openlibrary.org, pour que les vérifications ne chargent pas le vrai service et marchent sans réseau. Le fichier grandit d'étape en étape ; chaque partie donne les mots-clés à chercher, puis une solution complète en recours."
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Une association de lecteurs garde sa liste de livres à proposer dans un simple fichier CSV : un titre et un auteur par ligne. Elle passe à une application de catalogue qui importe un fichier JSON, et cette application veut, pour chaque livre, l'**identifiant de l'œuvre** chez Open Library, l'**année de première publication** et un **ISBN**. Personne ne va les chercher à la main.

**Open Library**, le catalogue ouvert de l'Internet Archive, a une API de recherche publique et gratuite. Dans ce lab, vous écrivez avec **Node seul**, sans dépendance, l'outil qui complète la liste avec cette API. Un service gratuit tient parce que ses clients se tiennent bien : vous lirez ses règles, puis vous les appliquerez une à une, un **User-Agent** qui vous identifie, **une requête à la fois** avec une pause, un **cache** pour ne jamais demander deux fois la même chose, et les **livres introuvables** traités sans tout arrêter.

**Niveau** : débutant sur les API HTTP. **Ce qu'il faut savoir** : lancer un script avec `node`, lire un fichier avec `node:fs` ([Lire et écrire des fichiers, les chemins](https://byte-layers.com/fr/bits/node-fs-paths)), `async` et `await` ([La boucle d'événements, async et await](https://byte-layers.com/fr/bits/node-async)). Ce qu'est une requête HTTP, un en-tête ou un code de statut est expliqué à son premier usage.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | créer la liste et la copie locale de l'API, lire les règles d'Open Library, faire une vraie requête | support |
| 02 | une recherche avec `fetch`, un User-Agent et un délai maximal | objectif |
| 03 | toute la liste, une requête à la fois, avec une pause | objectif |
| 04 | un cache sur le disque | objectif |
| 05 | les livres introuvables et les erreurs, moins guidé, puis le vrai service | objectif |

Chaque partie objectif vous donne ce qu'il faut écrire, le mot-clé à chercher et un lien vers sa documentation, un indice, un bouton de vérification, puis la solution en recours.

**Ce qu'il faut** : **Node.js 24** (LTS), un terminal, un éditeur de code, par exemple VS Code, et `curl` (livré avec macOS, Linux et Git pour Windows). **Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.

> 💡 **Remarque.** Les vérifications n'appellent jamais le vrai Open Library : elles lancent une **copie locale** de son API, sur le port 3025 de votre machine, qui rejoue des réponses enregistrées sur openlibrary.org le 30 novembre 2026. Elles marchent donc sans réseau. Deux blocs seulement appellent le vrai service, une requête à l'étape 01 et l'outil complet à la fin de l'étape 05 : sans réseau, ils échouent avec un message, et c'est le comportement attendu.

Tous vos fichiers vivent dans **`~/byte-layers/node/openlibrary-enrich`** : l'outil `enrich.mjs`, la liste `books.csv`, la copie locale de l'API dans `tools/`, et le cache dans `cache/`. La dernière étape dit comment tout supprimer.

Les boutons de vérification fonctionnent quand ce contenu est ouvert dans VS Code avec l'extension byte_layers : la page [Comment ça marche](https://byte-layers.com/fr/comment-ca-marche) explique comment l'installer.
