---
title: "Les Server-Sent Events : un flux du serveur vers la page"
description: "Avec les Server-Sent Events, la page ouvre une seule requête et le serveur garde la réponse ouverte pour y écrire un événement à chaque changement. Le format text/event-stream, l'objet EventSource et sa reconnexion automatique, ce qu'il faut écrire côté Node.js, et la limite : un seul sens."
tags:
  - bit
  - nodejs
  - http
  - realtime
  - sse
difficulty: intermediate
duration: 10
requires: "0.13.0"
contract:
  goal: "Envoyer un flux d'événements du serveur vers la page avec les Server-Sent Events."
  level: intermediate
  profile: [learner, professional]
  knows: ["les requêtes et réponses HTTP, leurs en-têtes", "un serveur HTTP en Node.js avec node:http", "le polling et le long polling", "les événements en JavaScript (addEventListener)"]
  subject: ["Server-Sent Events (SSE)", "type text/event-stream et son format (data, id, event, retry)", "EventSource côté page", "reconnexion automatique et Last-Event-ID", "flux à sens unique"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un guichet appelle un nouveau numéro toutes les trois secondes, et une page doit afficher le numéro appelé sans être rechargée. En polling, la page redemande sans cesse ; en long polling, elle rouvre une requête après chaque numéro. Les **Server-Sent Events** (SSE) vont plus loin : **une seule** requête, et le serveur y écrit un **événement** à chaque nouveau numéro, aussi longtemps que la page reste ouverte. Vous saurez lire ce flux, l'ouvrir côté page avec `EventSource`, l'écrire côté Node.js, et reconnaître ses limites.

**Prérequis** : le polling et le long polling, dans le bit [Polling et long polling : faire du temps réel avec de simples requêtes HTTP](https://byte-layers.com/fr/bits/http-polling), et un serveur écrit avec `node:http`, dans le bit [Un serveur HTTP avec l'API de Node](https://byte-layers.com/fr/bits/node-http-server).

# Quand seul le serveur a des nouvelles à donner

Un compteur, un fil de notifications, la progression d'une tâche longue, le texte d'une réponse générée mot à mot : dans tous ces cas, seul le serveur a des nouvelles à donner. Les SSE sont alors l'outil le plus simple. Ils restent du **HTTP ordinaire** : pas de nouveau protocole, rien de spécial à configurer sur un proxy. Ils font partie du standard HTML et marchent dans tous les navigateurs actuels.

## Une requête, une réponse qui ne se termine pas

La page ouvre le flux par une requête. Le serveur répond tout de suite `200`, avec le type **`text/event-stream`**, mais **n'appelle jamais `res.end()`**. La réponse reste ouverte, et le serveur y écrit un événement à chaque changement.

```scene
lesson: assets/sse.scene.json
step: stream
```

Côté page, c'est l'objet **`EventSource`** qui ouvre le flux et appelle `onmessage` à chaque événement reçu :

```javascript
const source = new EventSource('/events');
source.onmessage = (event) => {
  document.querySelector('#number').textContent = event.data;
};
```

## Le format : des lignes de texte

Un flux SSE est du **texte**, ligne par ligne. Chaque événement est une ou plusieurs lignes `champ: valeur`, terminées par une **ligne vide**. `curl -N` affiche ce flux tel qu'il passe, sans attendre la fin de la réponse (c'est le rôle de `-N`).

```scene
lesson: assets/sse.scene.json
step: format
```

Un événement peut porter quatre champs :

| Champ | Rôle |
|---|---|
| `data:` | la donnée de l'événement, lue dans `event.data` ; plusieurs lignes `data:` d'un même événement sont réunies, séparées par un retour à la ligne |
| `id:` | le numéro de l'événement ; le navigateur s'en souvient pour la reconnexion |
| `event:` | un nom d'événement ; la page l'écoute alors avec `source.addEventListener('nom', …)` au lieu de `onmessage` |
| `retry:` | le délai, en millisecondes, avant une reconnexion |

Côté Node.js, il suffit d'écrire ces lignes dans la réponse, sans la fermer, et d'arrêter quand la page s'en va :

```javascript
function events(req, res) {
  res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-cache' });
  res.write(`data: ${counter.number}\n\n`);                           // l'état actuel, tout de suite
  const stop = counter.onChange((n) => res.write(`data: ${n}\n\n`));  // puis chaque changement
  req.on('close', stop);                                              // la page est partie
}
```

`Cache-Control: no-cache` empêche un intermédiaire de garder le flux en cache. Le `req.on('close', …)` compte autant que le reste : sans lui, le serveur continuerait d'écrire pour une page fermée, et garderait en mémoire la fonction abonnée au compteur.

## Le flux coupé, EventSource se reconnecte seul

Une connexion longue finit toujours par tomber : serveur redémarré, réseau mobile, proxy qui coupe. `EventSource` s'en occupe : il attend quelques secondes, puis **rouvre** le flux, sans une ligne de code de votre part.

```scene
lesson: assets/sse.scene.json
step: reconnect
```

Si le serveur numérote ses événements avec `id:`, le navigateur envoie à la reconnexion l'en-tête **`Last-Event-ID`** avec le dernier numéro reçu. Au serveur, alors, de renvoyer ce que la page a manqué. Pour un compteur, l'état actuel suffit ; pour un fil de notifications, c'est ce qui évite d'en perdre.

## Du serveur vers la page, et c'est tout

Le flux ne va que **dans un sens** : la page ne peut rien écrire dans la réponse qu'elle reçoit. Pour envoyer quelque chose au serveur, elle fait une requête ordinaire, à côté.

```scene
lesson: assets/sse.scene.json
step: one-way
```

Deux autres limites à connaître :

- En **HTTP/1.1**, un navigateur n'ouvre qu'environ **six connexions** vers un même serveur. Chaque flux SSE en occupe une, aussi longtemps qu'il dure. Avec sept onglets ouverts sur la même application, le septième attend. En HTTP/2, les flux partagent une seule connexion et la limite disparaît en pratique.
- Le flux transporte du **texte** : un objet passe en JSON (`JSON.stringify` d'un côté, `JSON.parse(event.data)` de l'autre).

Quand la page doit, elle aussi, parler souvent au serveur (un chat, un jeu, un éditeur partagé), il faut un canal dans les deux sens : c'est WebSocket.

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "Les Server-Sent Events"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Que fait un serveur Node.js qui sert un flux SSE, après avoir écrit le premier événement ?"
    answers:
      - "Il appelle res.end(), et la page redemande"
      - "Il garde la réponse ouverte et y écrit chaque nouvel événement avec res.write()"
      - "Il ouvre une connexion vers la page"
    correct: 2
    explanation: "La réponse ne se termine pas : c'est ce qui permet au serveur de pousser autant d'événements qu'il veut sur une seule requête."
  - prompt: "Comment le navigateur sait-il qu'un événement est complet ?"
    answers:
      - "À la ligne vide qui suit ses lignes data:"
      - "À la fermeture de la connexion"
      - "Au point-virgule final"
    correct: 1
    explanation: "Une ligne vide termine l'événement ; d'où le \\n\\n à la fin de chaque res.write."
  - prompt: "Une page affiche un flux SSE et veut demander au serveur d'appeler le numéro suivant. Comment fait-elle ?"
    answers:
      - "Elle écrit dans l'objet EventSource"
      - "Elle envoie une requête à part, par exemple un fetch en POST"
      - "Elle ferme le flux et le rouvre"
    correct: 2
    explanation: "Le flux SSE ne va que du serveur vers la page."
```

## Récap

- Les **Server-Sent Events** : une seule requête, une réponse `text/event-stream` que le serveur **garde ouverte** et dans laquelle il écrit un **événement** à chaque changement.
- Le format est du **texte** : `data:` (et `id:`, `event:`, `retry:`), puis une **ligne vide**.
- Côté page, **`EventSource`** ouvre le flux, appelle `onmessage`, et **se reconnecte seul**, avec `Last-Event-ID` si les événements sont numérotés.
- Côté Node.js : `writeHead` avec le bon type, `res.write` à chaque changement, et l'arrêt sur **`req.on('close')`**.
- Le flux va **dans un seul sens** ; pour parler au serveur, une requête ordinaire, ou WebSocket.

📖 [Utiliser les Server-Sent Events (MDN)](https://developer.mozilla.org/fr/docs/Web/API/Server-sent_events/Using_server-sent_events) · [`EventSource` (MDN)](https://developer.mozilla.org/fr/docs/Web/API/EventSource) · [`response.write` dans `node:http`](https://nodejs.org/api/http.html#responsewritechunk-encoding-callback)

Pour aller plus loin : un canal dans les deux sens, dans le bit [WebSocket : un canal dans les deux sens, ouvert depuis HTTP](https://byte-layers.com/fr/bits/websocket-protocol). Pour écrire ce flux vous-même : le lab [Le même compteur en polling, long polling, SSE et WebSocket](https://byte-layers.com/fr/labs/realtime-native-lab).

```ack
J'ai compris
```
