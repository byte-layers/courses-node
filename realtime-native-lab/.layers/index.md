---
title: "Le même compteur en polling, long polling, SSE et WebSocket"
description: "Lab : un guichet dont le numéro appelé avance toutes les trois secondes, affiché en direct dans une page. Vous écrivez avec Node.js les quatre façons de tenir la page à jour : polling, long polling, Server-Sent Events, puis WebSocket avec la bibliothèque ws. Vous comptez ensuite les requêtes de chaque mode, dans l'onglet Réseau du navigateur et dans les statistiques du serveur."
tags:
  - lab
  - nodejs
  - realtime
  - websocket
difficulty: intermediate
duration: 120
introTitle: "Le lab"
requires: "0.13.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Faire le même compteur temps réel en polling, long polling, SSE et WebSocket, et mesurer la différence."
  goal_verbs: [implement, run, measure, observe]
  level: intermediate
  profile: [learner, professional]
  knows: ["JavaScript et les promesses", "Node.js et npm", "un serveur HTTP écrit avec node:http (createServer, req, res)", "les outils de développement du navigateur"]
  subject: ["polling", "long polling", "Server-Sent Events, EventSource", "WebSocket, la bibliothèque ws", "le coût en requêtes de chaque mode"]
  scaffold: from-scratch
  scaffold_reason: "Le projet part d'un dossier vide. Le routage HTTP du serveur et le compteur ne sont pas le sujet : ils sont donnés par une commande et expliqués. Chaque mode temps réel est écrit par l'apprenant des deux côtés : le script de la page (setInterval et fetch, fetch relancé, EventSource, WebSocket) à partir d'un squelette HTML, et le module serveur, un fichier chacun ; le dernier, WebSocket, avec moins de guidage. La mise en page HTML et CSS des pages est donnée."
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un **guichet** appelle ses clients par numéro, et le numéro appelé avance toutes les trois secondes. Une page l'affiche en grand, et doit le suivre **sans que personne ne la recharge**. Une page web ne sait que demander, et le serveur que répondre : comment la page apprend-elle que le numéro a changé ?

Vous écrivez le même compteur quatre fois, sur le même serveur Node.js : à chaque fois la page, côté navigateur, et la route qui lui répond, côté serveur.

| Étape | Mode | Ce que fait la page |
|---|---|---|
| 01 | (support) | le projet, le compteur et le serveur, avec ses statistiques |
| 02 | **polling** | redemande le numéro toutes les secondes |
| 03 | **long polling** | demande le numéro suivant ; le serveur garde la requête ouverte jusqu'à ce qu'il arrive |
| 04 | **Server-Sent Events** | ouvre un flux ; le serveur y écrit chaque nouveau numéro |
| 05 | **WebSocket** | ouvre un canal dans les deux sens, avec la bibliothèque `ws` ; la page peut aussi appeler le suivant |
| 06 | 🧪 mesure | les quatre pages ouvertes ensemble pendant une minute : combien de requêtes pour chacune ? |

À chaque étape, vous regardez la différence dans l'onglet **Réseau** (*Network*) du navigateur, et dans les statistiques du serveur, qui comptent les requêtes reçues par mode.

**Prérequis** : un serveur écrit avec `node:http`, ses objets `req` et `res`, `res.writeHead` et `res.end` (bit [Un serveur HTTP avec l'API de Node](https://byte-layers.com/fr/bits/node-http-server)). Les trois bits [Polling et long polling : faire du temps réel avec de simples requêtes HTTP](https://byte-layers.com/fr/bits/http-polling), [Les Server-Sent Events : un flux du serveur vers la page](https://byte-layers.com/fr/bits/server-sent-events) et [WebSocket : un canal dans les deux sens, ouvert depuis HTTP](https://byte-layers.com/fr/bits/websocket-protocol) expliquent les mécanismes avec des scènes ; le lab rappelle à chaque étape ce qu'il faut en savoir.

**Ce qu'il faut** :

- **Node.js 24** (LTS), avec npm ;
- un navigateur avec ses outils de développement : Chrome, Edge ou Firefox (les captures sont faites avec Chromium) ;
- `curl`, et un terminal où garder un onglet pour le serveur.

Vos fichiers vivent dans `~/byte-layers/node/realtime`. Le serveur écoute sur le port **3060** ; les vérifications lancent leur propre exemplaire de votre serveur sur le port **3069**, puis l'arrêtent : laissez ce port libre. La dernière étape dit comment tout supprimer.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git.

> 💡 **Remarque.** Les boutons de vérification fonctionnent quand ce contenu est ouvert dans VS Code avec l'extension byte_layers. Ils démarrent votre serveur sur le port 3069 avec un compteur accéléré, l'interrogent, puis l'arrêtent : ils ne touchent pas au serveur que vous laissez tourner sur le port 3060.
