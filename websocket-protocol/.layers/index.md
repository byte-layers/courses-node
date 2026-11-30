---
title: "WebSocket : un canal dans les deux sens, ouvert depuis HTTP"
description: "WebSocket commence par une requête HTTP qui demande à changer de protocole ; le serveur répond 101, et la connexion devient un canal où la page et le serveur s'envoient des trames quand ils veulent. La poignée de main, les trames, ce qu'elles coûtent, et ce que Node.js 24 sait faire seul : le client, pas le serveur."
tags:
  - bit
  - nodejs
  - http
  - realtime
  - websocket
difficulty: intermediate
duration: 10
requires: "0.13.0"
contract:
  goal: "Comprendre comment WebSocket ouvre un canal dans les deux sens à partir de HTTP."
  level: intermediate
  profile: [learner, professional]
  knows: ["les requêtes et réponses HTTP, leurs en-têtes et codes de statut", "un serveur HTTP en Node.js avec node:http", "le polling, le long polling et les Server-Sent Events", "npm install"]
  subject: ["protocole WebSocket", "poignée de main (Upgrade, 101 Switching Protocols, Sec-WebSocket-Key et Accept)", "trames dans les deux sens", "API WebSocket côté page", "client WebSocket global de Node.js, serveur par un paquet (ws, Socket.io)"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un guichet appelle un nouveau numéro toutes les trois secondes, et une page l'affiche sans être rechargée ; elle a aussi un bouton pour appeler le suivant. Les Server-Sent Events savent pousser chaque numéro vers la page, mais la page ne peut rien répondre sur le même flux. Pour un chat, un jeu ou un éditeur partagé, il faut que les deux côtés parlent quand ils veulent : c'est ce qu'offre **WebSocket**, un protocole à part, qui s'ouvre pourtant par une requête HTTP. Vous saurez comment se passe cette ouverture, ce qui circule ensuite, et ce qu'il faut à Node.js pour jouer le rôle du serveur.

**Prérequis** : le bit [Les Server-Sent Events : un flux du serveur vers la page](https://byte-layers.com/fr/bits/server-sent-events), et avant lui [Polling et long polling : faire du temps réel avec de simples requêtes HTTP](https://byte-layers.com/fr/bits/http-polling).

# WebSocket

WebSocket est un protocole standard (RFC 6455), présent dans tous les navigateurs actuels. Ses adresses commencent par **`ws://`**, ou **`wss://`** quand la connexion est chiffrée, comme `https://`. Il peut utiliser le même port que le site (80 et 443 par défaut) : un serveur Node.js peut servir ses pages et ses canaux WebSocket sur un seul port.

## La poignée de main : une requête HTTP qui demande à changer de protocole

Tout commence par une requête HTTP `GET`, avec deux en-têtes qui disent « gardons cette connexion, mais changeons de protocole ». Si le serveur accepte, il répond **`101 Switching Protocols`**, et à partir de là, plus personne ne parle HTTP sur cette connexion.

```scene
lesson: assets/websocket.scene.json
step: handshake
```

| En-tête | Rôle |
|---|---|
| `Connection: Upgrade` et `Upgrade: websocket` | la demande de changement de protocole |
| `Sec-WebSocket-Version: 13` | la version du protocole, toujours 13 |
| `Sec-WebSocket-Key` | une valeur au hasard, choisie par le navigateur |
| `Sec-WebSocket-Accept` (réponse) | la clé, combinée à une constante du protocole puis hachée : la preuve que le serveur a compris la demande WebSocket, et qu'il ne s'agit pas d'un vieux cache qui renvoie n'importe quoi |

Côté page, cette poignée de main tient en une ligne : `new WebSocket('ws://localhost:3060/')`. Dans l'onglet **Réseau** des outils de développement, la connexion apparaît comme une ligne de type `websocket` avec le statut `101`.

## Un canal dans les deux sens

Une fois le canal ouvert, les deux côtés s'envoient des **messages** quand ils veulent, sans requête ni réponse, sur la même connexion TCP. Le protocole les transporte dans des **trames** (*frames*) ; l'onglet **Messages** de la ligne `websocket` les affiche une par une, avec leur sens.

```scene
lesson: assets/websocket.scene.json
step: both-ways
```

Côté page, l'objet `WebSocket` reçoit dans `onmessage` et envoie avec `send()` :

```javascript
const socket = new WebSocket('ws://localhost:3060/');
socket.onmessage = (event) => {                       // le serveur a écrit
  const { number } = JSON.parse(event.data);
  document.querySelector('#number').textContent = number;
};
document.querySelector('#next').onclick = () => socket.send('next');   // la page écrit
```

Un message est du **texte** ou des **données binaires**. Comme avec les SSE, un objet passe en JSON. Contrairement aux SSE, il n'y a **pas de reconnexion automatique** : si la connexion tombe, l'événement `close` se déclenche, et c'est à vous de rouvrir un `WebSocket`.

## Une trame pèse quelques octets de plus que son contenu

Une requête HTTP transporte à chaque fois sa ligne de requête et ses en-têtes : adresse, navigateur, cookies, types acceptés, souvent plusieurs centaines d'octets. Une trame WebSocket, elle, n'ajoute que quelques octets à son contenu.

```scene
lesson: assets/websocket.scene.json
step: frames
```

Pour un message court, l'en-tête d'une trame fait **2 octets** dans le sens serveur vers page, et **6** dans l'autre sens : le navigateur y ajoute une clé de 4 octets qui brouille le contenu (le *masque*), une protection contre les proxys qui prendraient ces octets pour du HTTP. Avec des messages petits et fréquents, la différence avec le polling se compte en ordres de grandeur.

## Node.js 24 sait ouvrir un canal, pas en accepter

Depuis Node.js 22, un **client** WebSocket est disponible partout, comme dans le navigateur : la classe globale `WebSocket`. Mais `node:http` ne sait pas faire la poignée de main côté serveur : il faut un paquet.

```scene
lesson: assets/websocket.scene.json
step: node
```

| Besoin | Outil |
|---|---|
| ouvrir un canal depuis un script Node.js | `new WebSocket('ws://…')`, global, sans installation |
| accepter des canaux, avec le protocole seul | le paquet **`ws`** : `new WebSocketServer({ server })` s'attache au serveur HTTP existant |
| un chat, des salons, la reconnexion, des événements nommés | **Socket.io**, qui utilise WebSocket quand il le peut, et son propre protocole par-dessus |

Bun et Deno, eux, ont un serveur WebSocket intégré. Avec `ws`, le serveur du guichet tient en quelques lignes :

```javascript
import { WebSocketServer } from 'ws';

const wss = new WebSocketServer({ server });          // le serveur HTTP de node:http
wss.on('connection', (socket) => {
  socket.send(JSON.stringify({ number: counter.number }));
  const stop = counter.onChange((n) => socket.send(JSON.stringify({ number: n })));
  socket.on('message', (data) => { if (String(data) === 'next') counter.next(); });
  socket.on('close', stop);
});
```

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "WebSocket"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Par quoi commence une connexion WebSocket ?"
    answers:
      - "Par une requête HTTP GET avec Upgrade: websocket, à laquelle le serveur répond 101"
      - "Par une connexion directe du serveur vers la page"
      - "Par un flux text/event-stream"
    correct: 1
    explanation: "La poignée de main est du HTTP ; après la réponse 101, la même connexion transporte des trames WebSocket."
  - prompt: "Après la poignée de main, la page veut demander le numéro suivant. Que fait-elle ?"
    answers:
      - "Une nouvelle requête HTTP vers le serveur"
      - "socket.send('next') sur le canal déjà ouvert"
      - "Elle attend que le serveur le lui propose"
    correct: 2
    explanation: "Le canal va dans les deux sens : la page écrit sur la même connexion que celle où elle reçoit."
  - prompt: "Dans un script Node.js 24 sans aucun paquet, que pouvez-vous faire ?"
    answers:
      - "Ouvrir un serveur WebSocket avec node:http"
      - "Ouvrir un canal vers un serveur WebSocket avec new WebSocket(…), mais pas en accepter"
      - "Rien : WebSocket n'existe que dans le navigateur"
    correct: 2
    explanation: "Le client est global depuis Node.js 22 ; le serveur demande un paquet comme ws ou Socket.io."
```

## Récap

- **WebSocket** s'ouvre par une **poignée de main HTTP** : `Upgrade: websocket`, puis la réponse **`101 Switching Protocols`** ; `Sec-WebSocket-Key` et `Sec-WebSocket-Accept` prouvent que le serveur a compris.
- Ensuite, plus de requêtes : des **trames**, dans les **deux sens**, sur la même connexion, visibles dans l'onglet Réseau, ligne `websocket`, onglet Messages.
- Une trame ajoute **quelques octets** à son contenu, là où une requête HTTP répète tous ses en-têtes.
- Côté page : `new WebSocket(url)`, `onmessage`, `send()` ; **pas de reconnexion automatique**.
- **Node.js 24** a le **client** global, pas le serveur : le paquet **`ws`** pour le protocole seul, **Socket.io** pour les salons et la reconnexion.

📖 [L'API WebSocket (MDN)](https://developer.mozilla.org/fr/docs/Web/API/WebSockets_API) · [Écrire un serveur WebSocket : la poignée de main (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API/Writing_WebSocket_servers) · [Le client WebSocket de Node.js](https://nodejs.org/api/globals.html#class-websocket) · [Le paquet ws](https://github.com/websockets/ws) · [RFC 6455](https://www.rfc-editor.org/rfc/rfc6455)

Pour l'écrire vous-même, avec les trois autres techniques, et compter les requêtes : le lab [Le même compteur en polling, long polling, SSE et WebSocket](https://byte-layers.com/fr/labs/realtime-native-lab). Puis un chat avec salons et reconnexion : le lab [Un chat avec Socket.io : salons et reconnexion](https://byte-layers.com/fr/labs/socketio-lab).

```ack
J'ai compris
```
