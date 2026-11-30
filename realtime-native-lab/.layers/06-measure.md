---
title: "06 - 🧪 Mesurer : une minute, quatre pages, combien de requêtes ?"
description: "Les quatre pages ouvertes en même temps pendant une minute, les statistiques du serveur pour chaque mode, et le tableau qui compare polling, long polling, SSE et WebSocket. Puis le récap et le nettoyage."
---

Chaque étape a montré un mode seul. Cette expérience les met côte à côte, sur la même minute et le même guichet, pour chiffrer ce que chacun coûte.

## 06.1 - Une minute avec les quatre pages ouvertes

<!-- goal: run, measure -->

Pour que les statistiques partent de zéro, redémarrez le serveur : dans le terminal **Serveur**, Ctrl+C, puis la même commande.

```bash
cd ~/byte-layers/node/realtime && node --watch server.js
```

Ouvrez ensuite les quatre pages, chacune dans son onglet, le plus vite possible, puis attendez une minute sans rien toucher :

- http://localhost:3060/polling.html
- http://localhost:3060/long-polling.html
- http://localhost:3060/sse.html
- http://localhost:3060/websocket.html

Les quatre affichent le même numéro, au même moment ou presque. Au bout d'une minute, demandez les statistiques dans le premier terminal :

```bash
curl http://localhost:3060/stats
```

Voici ce qu'a donné une minute sur la machine de test :

```json
{"polling":60,"long-polling":22,"sse":1,"websocket":1}
```

Vos nombres seront proches. Un navigateur ralentit parfois les minuteurs d'un onglet caché : le polling peut perdre quelques requêtes, sans changer l'ordre de grandeur.

| Mode | Requêtes en une minute | Retard d'affichage | Sens | Reconnexion |
|---|---|---|---|---|
| polling, toutes les secondes | ≈ 60, dont deux sur trois pour rien | jusqu'à 1 s | page vers serveur | à chaque requête, de fait |
| long polling | ≈ 20, une par numéro, plus la première | un aller-retour | page vers serveur | à écrire soi-même |
| Server-Sent Events | 1 | quasi nul | serveur vers page | automatique (`EventSource`) |
| WebSocket | 1 connexion | quasi nul | les deux | à écrire soi-même (ou une bibliothèque) |

```quiz
title: "Lire la mesure"
tracksProgress: true
showNotice: false
questions:
  - prompt: "Le guichet change de numéro toutes les 3 secondes. Pourquoi le polling envoie-t-il environ trois fois plus de requêtes que le long polling ?"
    answers:
      - "Parce que le long polling perd des numéros"
      - "Parce que le polling demande toutes les secondes, que le numéro ait changé ou non, alors que le long polling n'obtient une réponse qu'au changement"
      - "Parce que le serveur répond plus lentement au polling"
    correct: 2
    explanation: "Une requête par seconde contre une par numéro : deux réponses sur trois du polling répètent le numéro précédent."
  - prompt: "La page doit envoyer des messages au serveur aussi souvent qu'elle en reçoit (un chat, un jeu). Quel mode convient ?"
    answers:
      - "Les Server-Sent Events, puisqu'ils ne font qu'une requête"
      - "WebSocket, le seul canal des quatre où les deux côtés envoient quand ils veulent"
      - "Le long polling, en raccourcissant le délai de 25 secondes"
    correct: 2
    explanation: "Les SSE ne vont que du serveur vers la page ; pour l'autre sens, il faut des requêtes à part. WebSocket fait les deux sur la même connexion."
  - prompt: "Vous arrêtez puis relancez le serveur. Parmi les trois pages qui gardent une connexion ouverte (long polling, SSE, WebSocket), laquelle se remet à jour toute seule, sans rechargement ?"
    answers:
      - "La page SSE, parce qu'EventSource se reconnecte de lui-même"
      - "La page WebSocket, parce que le protocole se reconnecte de lui-même"
      - "Aucune des trois"
    correct: 1
    explanation: "EventSource réessaie tout seul. WebSocket et le long polling écrit à la main s'arrêtent sur l'erreur. Le polling, lui, repart aussi : setInterval continue d'appeler fetch à chaque seconde."
```

Pour choisir, partez du besoin. Des nouvelles rares, peu de visiteurs, une infrastructure qui ne connaît que des requêtes courtes : le polling suffit, réglé à la bonne période. Un flux du serveur vers la page (notifications, cours de bourse, progression d'une tâche) : les **SSE**, qui restent du HTTP ordinaire. Des échanges dans les deux sens et fréquents (chat, jeu, édition à plusieurs) : **WebSocket**. Le long polling sert surtout là où ni l'un ni l'autre ne passent, derrière un vieux proxy par exemple ; c'est ce que des bibliothèques comme Socket.io utilisent en secours.

## Récap

- Le **polling** redemande à intervalle fixe : simple, mais la plupart des réponses répètent la précédente, et le retard dépend de la période.
- Le **long polling** garde la réponse ouverte jusqu'au changement : une requête par nouvelle, un abonnement côté serveur, un délai maximal, et un nettoyage quand le client part (l'événement **`close`**).
- Les **Server-Sent Events** gardent une seule réponse ouverte en **`text/event-stream`** : le serveur y écrit des messages `data:` avec **`res.write`**, sans `res.end`, et **`EventSource`** se reconnecte tout seul. Un seul sens.
- **WebSocket** commence par une poignée de main HTTP (**`101 Switching Protocols`**), puis échange des **trames** dans les deux sens. Node.js 24 a un client intégré ; le serveur demande une bibliothèque, comme **`ws`**.
- L'onglet **Network** et un simple compteur côté serveur suffisent pour **mesurer** : une minute, soixante requêtes, une vingtaine, une seule.

Pour aller plus loin : [un chat avec Socket.io, ses salons et sa reconnexion](https://byte-layers.com/fr/labs/socketio-lab), qui ajoute à WebSocket ce que `ws` laisse à écrire.

## Nettoyage

Arrêtez le serveur dans le terminal **Serveur** (Ctrl+C), et fermez les onglets des pages. Le lab ne laisse rien hors de son dossier : pour tout effacer, supprimez `~/byte-layers/node/realtime`.

```bash
rm -r ~/byte-layers/node/realtime
```
