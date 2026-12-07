---
title: "Polling et long polling : faire du temps réel avec de simples requêtes HTTP"
description: "En HTTP, le serveur ne parle que si on lui demande. Pour qu'une page suive un numéro qui change, elle peut redemander toutes les secondes (polling), ou laisser le serveur garder sa requête ouverte jusqu'au changement (long polling). Comment chacun marche, et ce qu'il coûte en requêtes et en retard."
tags:
  - bit
  - nodejs
  - http
  - realtime
  - polling
difficulty: intermediate
duration: 10
requires: "0.13.0"
contract:
  goal: "Comprendre le polling et le long polling, et ce qu'ils coûtent."
  level: intermediate
  profile: [learner, professional]
  knows: ["les requêtes et réponses HTTP", "un serveur HTTP en Node.js avec node:http", "fetch et setInterval dans une page", "l'onglet Réseau des outils de développement du navigateur"]
  subject: ["modèle requête-réponse de HTTP", "polling (interrogation à intervalle fixe)", "long polling (requête gardée ouverte)", "coût en requêtes et en retard"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un guichet appelle les numéros les uns après les autres, et une page affiche le numéro appelé. Le serveur Node.js connaît ce numéro ; la page, elle, ne le connaît que si elle le demande. Vous saurez pourquoi HTTP ne permet pas au serveur de prévenir la page, et comment deux techniques contournent ce manque avec de simples requêtes : le **polling** et le **long polling**, avec ce que chacune coûte.

**Prérequis** : un serveur HTTP écrit avec `node:http`, ce qu'enseigne le bit [Un serveur HTTP avec l'API de Node](https://byte-layers.com/fr/bits/node-http-server).

# Le temps réel avec de simples requêtes HTTP

Sur le web, « temps réel » veut dire que la page apprend un changement **peu après** qu'il a eu lieu sur le serveur, sans que l'utilisateur recharge. C'est le cas d'un compteur de file d'attente, d'une notification, du prix d'une enchère ou d'un message de chat. Les deux plus anciennes façons d'y arriver, le **polling** et le **long polling**, n'utilisent que des requêtes HTTP ordinaires.

## En HTTP, le serveur ne parle que si on lui demande

HTTP suit un modèle **requête-réponse** : le client envoie une requête, le serveur renvoie **une** réponse, et l'échange est fini. Le serveur n'a aucun moyen d'envoyer quelque chose à la page de lui-même : il ne sait même pas qu'elle existe tant qu'elle ne l'a pas appelé.

```scene
lesson: assets/polling.scene.json
step: ask
```

La page a donc deux choix : **redemander** souvent, ou demander d'une façon qui laisse le serveur répondre **plus tard**.

## Le polling : redemander toutes les secondes

Le **polling** (*interrogation*) est la solution la plus simple : la page redemande le numéro à intervalle fixe. Le serveur n'a rien de spécial à faire ; une route ordinaire, `GET /number`, suffit.

```scene
lesson: assets/polling.scene.json
step: polling
```

Côté page, `setInterval` lance chaque seconde un `fetch` de la route, puis écrit le numéro reçu dans la page :

```javascript
// dans la page
setInterval(async () => {
  const { number } = await (await fetch('/number')).json();
  document.querySelector('#number').textContent = number;
}, 1000);
```

Deux défauts se lisent dans la scène. Le **retard** : un changement n'est vu qu'à la requête suivante, donc jusqu'à une seconde plus tard. Raccourcir l'intervalle réduit le retard, mais multiplie les requêtes. Le **gaspillage** : quand rien ne change, chaque réponse répète la précédente. Avec un numéro qui change toutes les trois secondes, deux requêtes sur trois ne servent à rien, et chacune transporte ses en-têtes HTTP complets.

## Le long polling : le serveur garde la requête ouverte

Pour ne plus envoyer de requêtes pour rien, le **long polling** inverse l'attente : la page demande « le numéro **suivant** », et le serveur **ne répond pas** tant que le numéro n'a pas changé. Il garde l'objet réponse (`res`) de côté, et ne l'utilise qu'au changement. Dès qu'elle reçoit la réponse, la page relance la même question.

```scene
lesson: assets/polling.scene.json
step: long-polling
```

Côté serveur, les réponses en attente vont dans un ensemble ; `reply` écrit le numéro en JSON et termine la réponse :

```javascript
// dans le serveur : GET /number/next?since=7
const waiting = new Set();
function nextNumber(req, res, since) {
  if (counter.number !== since) return reply(res);   // déjà changé : réponse immédiate
  waiting.add(res);                                  // sinon, on garde la réponse
  req.on('close', () => waiting.delete(res));        // la page est partie
}
counter.onChange(() => { for (const res of waiting) reply(res); waiting.clear(); });
```

Le paramètre `since` dit quel numéro la page connaît déjà : si le numéro a changé entre deux requêtes, le serveur répond aussitôt, et rien n'est perdu. En échange, le serveur doit **garder une connexion ouverte pour chaque page** qui attend. La page, de son côté, doit gérer les coupures : un proxy peut fermer une requête trop longue, et il faut alors la relancer.

## Six secondes, deux pages : combien de requêtes ?

Le même guichet sert deux pages pendant six secondes : l'une en polling, l'autre en long polling.

```scene
lesson: assets/polling.scene.json
step: cost
```

| | Polling (1 s) | Long polling |
|---|---|---|
| Requêtes | une par seconde, qu'il y ait du nouveau ou non | une par changement |
| Retard | jusqu'à l'intervalle choisi | presque nul |
| Serveur | une route ordinaire | une réponse gardée par page en attente |
| Quand le choisir | une donnée qui change rarement, peu de pages, la simplicité avant tout | des changements irréguliers, quand le retard compte et qu'on ne peut pas utiliser mieux |

Sur une minute, avec un numéro qui change toutes les trois secondes, une page en polling envoie une soixantaine de requêtes, une page en long polling une vingtaine.

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "Polling et long polling"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Pourquoi un serveur HTTP ne peut-il pas prévenir une page qu'un numéro a changé ?"
    answers:
      - "Parce que HTTP suit un modèle requête-réponse : le serveur ne répond qu'à une requête de la page"
      - "Parce que Node.js ne sait pas écrire dans une connexion ouverte"
      - "Parce que le navigateur bloque les réponses qui arrivent trop tard"
    correct: 1
    explanation: "Le serveur ne fait que répondre. Le polling et le long polling sont deux façons de lui donner une requête à laquelle répondre."
  - prompt: "Une page en polling interroge le serveur toutes les 5 secondes. Le numéro change juste après une requête. Quand la page l'affiche-t-elle ?"
    answers:
      - "Aussitôt"
      - "À la requête suivante, presque 5 secondes plus tard"
      - "Jamais, il faut recharger la page"
    correct: 2
    explanation: "Le retard du polling peut aller jusqu'à son intervalle."
  - prompt: "En long polling, que fait le serveur d'une requête GET /number/next?since=7 si le numéro est encore 7 ?"
    answers:
      - "Il répond 7 tout de suite"
      - "Il répond une erreur 404"
      - "Il garde la réponse ouverte et ne l'envoie qu'au passage à 8"
    correct: 3
    explanation: "C'est tout le principe : la requête reste ouverte jusqu'au changement, puis la page relance la question."
```

## Récap

- HTTP suit un modèle **requête-réponse** : le serveur ne peut rien envoyer à une page **sans requête**.
- Le **polling** redemande à **intervalle fixe** : simple, mais en retard jusqu'à l'intervalle, et la plupart des réponses répètent la précédente.
- Le **long polling** fait **attendre la réponse** jusqu'au changement, puis la page relance : presque pas de retard, une requête par changement, mais une connexion gardée par page et des coupures à gérer.
- Les deux restent des requêtes HTTP ordinaires, chacune avec ses en-têtes : elles marchent partout, même derrière les proxys les plus anciens.

📖 [`setInterval` (MDN)](https://developer.mozilla.org/fr/docs/Web/API/Window/setInterval) · [`fetch` (MDN)](https://developer.mozilla.org/fr/docs/Web/API/Window/fetch) · [L'objet réponse de `node:http`](https://nodejs.org/api/http.html#class-httpserverresponse)

Pour aller plus loin : un flux que le serveur garde ouvert pour envoyer autant de messages qu'il veut, dans le bit [Les Server-Sent Events : un flux du serveur vers la page](https://byte-layers.com/fr/bits/server-sent-events). Pour l'écrire vous-même, le lab [Le même compteur en polling, long polling, SSE et WebSocket](https://byte-layers.com/fr/labs/realtime-native-lab).

```ack
J'ai compris
```
