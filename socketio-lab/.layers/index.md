---
title: "Un chat avec Socket.io : salons et reconnexion"
description: "Lab : un petit chat dans le navigateur, servi par Express et Socket.io. Vous branchez Socket.io des deux côtés, diffusez les messages à tous, les rangez par salons, puis regardez ce qui se passe quand la connexion tombe : la reconnexion automatique, ce qu'elle ne rattrape pas, et la reprise de session qui rend les messages manqués."
tags:
  - lab
  - nodejs
  - realtime
  - socketio
difficulty: intermediate
duration: 100
introTitle: "Le lab"
requires: "0.13.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Construire un petit chat avec Socket.io, avec des salons et la reconnexion."
  goal_verbs: [install, implement, connect, run]
  level: intermediate
  profile: [learner, professional]
  knows: ["JavaScript dans la page : le DOM et les événements", "Node.js et npm", "Express : une application, express.static", "ce qu'est un WebSocket"]
  subject: ["Socket.io : serveur et client", "événements émis et écoutés", "diffusion à tous", "salons (rooms)", "reconnexion automatique et reprise de session"]
  scaffold: from-scratch
  scaffold_reason: "Le projet part d'un dossier vide et l'apprenant installe lui-même Socket.io. La page HTML et le code qui affiche les messages ne sont pas le sujet : ils sont donnés. Tout ce qui parle Socket.io, côté serveur et côté page, est écrit par l'apprenant ; les salons, avec moins de guidage."
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un **chat** est le cas d'école du temps réel : chacun envoie quand il veut, et tout le monde reçoit aussitôt. Vous en construisez un petit, dans le navigateur, avec **Socket.io** : une bibliothèque qui ouvre une connexion WebSocket entre la page et le serveur, et y ajoute ce que le protocole seul ne donne pas, des **événements nommés**, des **salons** et la **reconnexion**.

| Étape | Ce que vous faites |
|---|---|
| 01 | le projet, l'installation d'Express et de Socket.io, la page du chat servie par Express |
| 02 | brancher Socket.io côté serveur et côté page : la connexion et son état |
| 03 | envoyer un message et le diffuser à tous, entre deux fenêtres |
| 04 | ranger les messages par salons (moins guidé) |
| 05 | couper le serveur, puis le réseau : la reconnexion automatique, et la reprise de session qui rend les messages manqués |

Le lab suit le [tutoriel officiel de Socket.io](https://socket.io/docs/v4/tutorial/introduction) dans ses grandes lignes, avec des salons en plus et sans base de données.

**Prérequis** : une application Express et `express.static` (bit [Express : routes, middlewares, vues et formulaires](https://byte-layers.com/fr/bits/express-basics)), le DOM et les événements dans la page, et ce qu'est un WebSocket (bit [WebSocket : un canal dans les deux sens, ouvert depuis HTTP](https://byte-layers.com/fr/bits/websocket-protocol)). Socket.io lui-même est le sujet : chaque fonction est expliquée à sa première apparition.

**Ce qu'il faut** :

- **Node.js 24** (LTS), avec npm ;
- un navigateur, où ouvrir deux fenêtres côte à côte ;
- un terminal où garder un onglet pour le serveur.

Vos fichiers vivent dans `~/byte-layers/node/chat`. Le serveur écoute sur le port **3061** ; les vérifications lancent leur propre exemplaire de votre serveur sur le port **3068**, s'y connectent avec le client Socket.io, puis l'arrêtent : laissez ce port libre. La dernière étape dit comment tout supprimer.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.

> 💡 **Remarque.** Les boutons de vérification fonctionnent quand ce contenu est ouvert dans VS Code avec l'extension byte_layers. Ils se servent du client Socket.io que le serveur fournit au navigateur, chargé dans Node.js : rien d'autre à installer.
