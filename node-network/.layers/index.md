---
title: "Node.js et le réseau : TCP, UDP et HTTP"
description: "Node.js sait être client et serveur, et pas seulement en HTTP : un serveur TCP de dix lignes avec le module net, testé avec nc ; des messages UDP avec dgram ; puis une requête HTTP tapée à la main, pour voir que HTTP n'est que du texte au-dessus de TCP."
tags:
  - bit
  - nodejs
  - network
  - http
difficulty: intermediate
duration: 15
requires: "0.10.0"
contract:
  goal: "Savoir que Node sait être client et serveur sur plusieurs protocoles, et situer HTTP parmi eux."
  level: intermediate
  profile: [learner, professional]
  knows: ["écrire et lancer un script Node.js", "import des modules ES", "les événements et les fonctions de rappel (callbacks)", "ouvrir deux terminaux"]
  subject: ["client et serveur", "port", "TCP et le module net", "UDP et le module dgram", "datagramme", "HTTP au-dessus de TCP", "nc (netcat)"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

On associe souvent Node.js aux sites web, donc à HTTP. Mais Node parle aussi les protocoles du dessous : il peut **écouter** sur un port, ou **se connecter** à un autre programme, en **TCP** comme en **UDP**. Vous verrez un serveur TCP de dix lignes testé avec `nc`, des messages UDP qui partent sans connexion, puis une requête HTTP tapée à la main : HTTP n'est que du texte envoyé sur une connexion TCP.

**Prérequis** : [La boucle d'événements et l'asynchrone](https://byte-layers.com/fr/bits/node-async), pour les fonctions appelées quand un événement arrive, et [Les modules : import et export](https://byte-layers.com/fr/bits/node-modules).

# Node.js et le réseau

Deux programmes qui se parlent par le réseau ont chacun un rôle. Le **serveur** ouvre un **port**, un numéro de porte sur sa machine (3040, par exemple), et attend. Le **client** connaît l'adresse de la machine et ce numéro : c'est lui qui prend l'initiative de se connecter. Node.js sait écrire les deux.

## Client et serveur : deux rôles, un même langage

Un serveur Node.js appelle **`listen(port)`** pour ouvrir son port ; un client Node.js appelle **`connect(port, adresse)`**, ou `fetch(adresse)` pour HTTP. Regardez les deux rôles se mettre en place :

```scene
lesson: assets/network.scene.json
step: roles
```

Chaque protocole a son module dans Node, livré avec lui, sans rien installer :

| Module | Protocole | Côté serveur | Côté client |
|---|---|---|---|
| `node:net` | TCP | `createServer`, `listen` | `connect` |
| `node:dgram` | UDP | `createSocket`, `bind` | `createSocket`, `send` |
| `node:http` | HTTP, au-dessus de TCP | `createServer`, `listen` | `request`, ou `fetch` |

## TCP avec `net` : un serveur en dix lignes

**TCP** ouvre une **connexion** entre deux programmes : un canal dans les deux sens, où les octets arrivent **dans l'ordre**, sans perte. Ce serveur renvoie en majuscules chaque ligne reçue. Le fichier `tcp-echo.js` :

```javascript
import { createServer } from "node:net";

const server = createServer((socket) => {
  console.log("Client connecté :", socket.remoteAddress);
  socket.write("Bonjour ! Tapez une ligne.\n");
  socket.on("data", (data) => socket.write(data.toString().toUpperCase()));
  socket.on("end", () => console.log("Client parti"));
});

server.listen(3040, () => console.log("Serveur TCP sur le port 3040"));
```

La fonction donnée à `createServer` est appelée à **chaque connexion**, avec un `socket`, l'extrémité de la connexion côté serveur. Lancez `node tcp-echo.js` dans un terminal, puis, dans un second, l'outil **`nc`** (*netcat*), qui ouvre une connexion TCP et y envoie ce que vous tapez :

```scene
lesson: assets/network.scene.json
step: tcp
```

Le terminal du serveur affiche alors `Client connecté : ::1`, puis `Client parti` au Ctrl+C. `::1` est l'adresse de la machine elle-même en IPv6 ; si `localhost` est résolu en IPv4 chez vous, vous lirez `::ffff:127.0.0.1`. `nc` est livré avec macOS et la plupart des Linux ; sous Windows, un client Node.js de quelques lignes fait la même chose avec `connect`.

## UDP avec `dgram` : des messages sans connexion

**UDP** n'ouvre pas de connexion : il envoie des **datagrammes**, des messages isolés, sans garantie d'arrivée ni d'ordre, et sans accusé de réception. Il sert là où un message perdu compte moins qu'un message en retard : DNS, jeux en réseau, mesures envoyées en continu. Le récepteur, `udp-recepteur.js` :

```javascript
import { createSocket } from "node:dgram";

const socket = createSocket("udp4");
socket.on("message", (msg, rinfo) => console.log(`Reçu « ${msg} » de ${rinfo.address}:${rinfo.port}`));
socket.bind(3040, () => console.log("En écoute UDP sur le port 3040"));
```

L'émetteur, `udp-emetteur.js`, envoie un message et se ferme :

```javascript
import { createSocket } from "node:dgram";

const socket = createSocket("udp4");
socket.send("température 21.5", 3040, "127.0.0.1", () => socket.close());
```

Le même port 3040 sert ici en UDP : un port TCP et un port UDP de même numéro sont deux portes différentes. Regardez la différence avec TCP quand personne n'écoute :

```scene
lesson: assets/network.scene.json
step: udp
```

Sans récepteur, `node udp-emetteur.js` se termine sans erreur : le message est perdu, et personne ne le sait. Un client TCP vers un port fermé, lui, s'arrête sur `Error: connect ECONNREFUSED 127.0.0.1:3040`.

## HTTP : du texte au-dessus de TCP

**HTTP**, le protocole du web, ne réinvente pas le transport : un client HTTP ouvre une connexion TCP, y écrit une **requête** en texte, et le serveur répond en texte. Ce serveur, `http-bonjour.js`, utilise le module `node:http` :

```javascript
import { createServer } from "node:http";

const server = createServer((req, res) => {
  console.log(req.method, req.url);
  res.setHeader("Content-Type", "text/plain; charset=utf-8");
  res.end("Bonjour depuis Node\n");
});

server.listen(3041, () => console.log("http://localhost:3041"));
```

Pour voir ce que `curl` et le navigateur envoient à votre place, tapez la requête vous-même dans `nc` : une ligne de demande, un en-tête `Host`, puis une ligne vide.

```scene
lesson: assets/network.scene.json
step: http
```

`curl http://localhost:3041/livres` affiche le même corps, `Bonjour depuis Node`, sans les en-têtes (`curl -i` les montre). Le serveur, lui, écrit `GET /livres` dans son terminal : c'est le même échange.

> 📖 [Le module net](https://nodejs.org/docs/latest-v24.x/api/net.html#netcreateserveroptions-connectionlistener) · [Le module dgram](https://nodejs.org/docs/latest-v24.x/api/dgram.html#socketsendmsg-offset-length-port-address-callback) · [Le module http](https://nodejs.org/docs/latest-v24.x/api/http.html#httpcreateserveroptions-requestlistener) · [Un aperçu d'HTTP (MDN)](https://developer.mozilla.org/fr/docs/Web/HTTP/Guides/Overview)

## Trois questions sur les protocoles

```quiz
title: "Node.js et le réseau"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Un émetteur UDP envoie un message vers un port où rien n'écoute. Que se passe-t-il pour lui ?"
    answers:
      - "Il s'arrête sur l'erreur ECONNREFUSED"
      - "Rien : le message est perdu et l'émetteur se termine sans erreur"
      - "Le message attend qu'un récepteur démarre"
    correct: 2
    explanation: "UDP n'ouvre pas de connexion et n'attend aucun accusé de réception : rien ne prévient l'émetteur. ECONNREFUSED est la réponse de TCP, qui tente d'ouvrir une connexion."
  - prompt: "Quel lien y a-t-il entre HTTP et TCP ?"
    answers:
      - "Aucun : ce sont deux protocoles concurrents"
      - "HTTP est du texte envoyé sur une connexion TCP"
      - "TCP est une version plus rapide d'HTTP"
    correct: 2
    explanation: "Un client HTTP ouvre une connexion TCP et y écrit sa requête en texte ; nc permet de la taper à la main. HTTP/3 utilise un autre transport, QUIC, mais le module node:http sert HTTP/1.1 sur TCP."
  - prompt: "Dans un serveur `net.createServer((socket) => { … })`, quand la fonction est-elle appelée ?"
    answers:
      - "Une fois, au démarrage du serveur"
      - "À chaque nouvelle connexion d'un client"
      - "À chaque ligne reçue"
    correct: 2
    explanation: "La fonction reçoit le socket de chaque nouvelle connexion. Les lignes reçues, elles, arrivent par l'événement data de ce socket."
```

## Récap

- Un **serveur** ouvre un **port** et attend (`listen`) ; un **client** se connecte à une adresse et un port (`connect`, `fetch`). Node.js écrit les deux.
- **TCP** (`node:net`) : une **connexion** dans les deux sens, des octets dans l'ordre et sans perte ; `nc` sert à le tester.
- **UDP** (`node:dgram`) : des **datagrammes** isolés, sans connexion ni garantie ; un message perdu ne prévient personne.
- **HTTP** (`node:http`) : du texte envoyé sur une connexion TCP, une requête puis une réponse, chacune avec ses en-têtes.

La suite, côté serveur HTTP : [Un serveur HTTP avec l'API de Node](https://byte-layers.com/fr/bits/node-http-server).

```ack
J'ai compris
```
