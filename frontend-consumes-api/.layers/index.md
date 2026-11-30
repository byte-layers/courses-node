---
title: "Appeler une API depuis une page : créer, modifier, supprimer"
description: "fetch ne sert pas qu'à lire : avec method, headers et body, une page crée, modifie et supprime par l'API. Tester response.ok, envoyer le bon Content-Type, ne pas lire le corps d'un 204, et afficher dans la page les trois états qui comptent : ça charge, l'API refuse, l'API ne répond pas."
tags:
  - bit
  - javascript
  - api
  - fetch
  - web
difficulty: intermediate
duration: 15
requires: "0.13.0"
contract:
  goal: "Appeler une API depuis une page en JavaScript : créer, modifier, supprimer, et gérer chargement et erreurs."
  level: intermediate
  profile: [learner, professional]
  knows: ["fetch, les promesses, async et await", "le DOM : sélectionner, créer et modifier des éléments", "les événements, dont submit et preventDefault", "les verbes et codes d'une API REST"]
  subject: ["options de fetch : method, headers, body", "response.ok et response.status", "Content-Type: application/json", "réponse 204 sans corps", "états de chargement et d'erreur", "erreur réseau"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Une page qui consomme une API ne fait pas que lire : elle crée un emprunt depuis un formulaire, le marque rendu d'une case à cocher, le supprime d'un bouton. Vous saurez écrire ces appels avec `fetch` (méthode, en-têtes, corps), interpréter leur réponse, et montrer dans la page ce qui se passe : un chargement en cours, un refus de l'API, une API injoignable.

**Prérequis** : `fetch`, `async` et `await` pour lire des données, ce qu'enseigne le bit [Données JSON et fetch : charger des données depuis un serveur](https://byte-layers.com/fr/bits/json-fetch) ; le DOM et ses événements, dans [Le DOM : la page vue par JavaScript](https://byte-layers.com/fr/bits/dom) et [Les événements : réagir aux actions du visiteur](https://byte-layers.com/fr/bits/dom-events) ; les verbes et codes d'une API, dans [Une API REST : ressources, verbes et codes de réponse](https://byte-layers.com/fr/bits/rest-api). Le front et l'API sont sur deux origines : si la console parle de CORS, voyez [CORS : une page qui appelle une API d'une autre origine](https://byte-layers.com/fr/bits/cors).

# Appeler une API depuis une page

Les exemples visent une API d'emprunts de livres sur `http://localhost:3052` (`GET` et `POST /loans`, `PUT` et `DELETE /loans/:id`), appelée par une page servie sur `http://localhost:3053`. Le script range l'adresse de l'API dans une constante, pour la changer en un seul endroit :

```javascript
const API = 'http://localhost:3052';
```

## Lire : tester `response.ok`, puis lire le JSON

Lire une collection demande **deux attentes** : `await fetch(…)` rend la réponse dès que son statut et ses en-têtes sont arrivés, puis `await response.json()` lit le corps. Entre les deux, on teste le statut.

```scene
lesson: assets/front.scene.json
step: read
```

En code, les deux attentes et le test du statut tiennent en cinq lignes :

```javascript
const response = await fetch(`${API}/loans`);
if (!response.ok) {
  throw new Error(`erreur HTTP ${response.status}`);
}
const loans = await response.json();
```

**`response.ok`** vaut `true` pour un statut entre 200 et 299. C'est le test qu'on oublie le plus : `fetch` ne rejette **pas** sa promesse sur un 404 ou un 400. Pour lui, une réponse est arrivée, la requête a réussi ; c'est au code de regarder le statut.

## Créer : POST, un en-tête et un corps en JSON

Pour envoyer des données, `fetch` reçoit un second argument, un objet d'**options**.

```scene
lesson: assets/front.scene.json
step: create
```

Voici la création d'un emprunt, avec ses trois options :

```javascript
const response = await fetch(`${API}/loans`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ title: 'Dune', borrower: 'Karim', dueDate: '2026-12-15' }),
});
const loan = await response.json(); // 201 : l'emprunt créé, avec son id
```

| Option | Ce qu'elle porte |
|---|---|
| `method` | le verbe : `'POST'`, `'PUT'`, `'DELETE'` ; `'GET'` par défaut |
| `headers` | les en-têtes ; ici **`Content-Type: application/json`**, qui dit à l'API comment lire le corps |
| `body` | le corps, un **texte** : `JSON.stringify` transforme l'objet en JSON |

Sans l'en-tête, le navigateur annonce un corps `text/plain` : l'API ne le lit pas comme du JSON ; si elle valide ses entrées, elle répond `400`. Les champs d'un formulaire se lisent d'un coup avec `Object.fromEntries(new FormData(form))`, qui donne un objet `{ title: …, borrower: …, dueDate: … }` à partir des attributs `name` des champs.

## Modifier et supprimer : PUT, DELETE et le 204 sans corps

`PUT` **remplace** l'emprunt : on envoie l'objet complet, pas seulement le champ changé. Après la réponse, on garde ce que l'API a renvoyé : c'est lui qui fait foi.

```scene
lesson: assets/front.scene.json
step: update
```

Les deux appels s'écrivent ainsi, pour un `loan` lu plus tôt dans la collection :

```javascript
// Marquer rendu : l'emprunt complet, sans son id, avec returned inversé
const { id, ...fields } = loan;
const response = await fetch(`${API}/loans/${id}`, {
  method: 'PUT',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ ...fields, returned: !loan.returned }),
});

// Supprimer : 204, rien à lire
await fetch(`${API}/loans/${id}`, { method: 'DELETE' });
```

Un **204 No Content** n'a pas de corps : `response.json()` y lèverait une erreur de lecture (`Unexpected end of JSON input`). On teste `response.status === 204` avant de lire.

## Chargement, erreur de l'API, API injoignable

Une page honnête montre trois situations, qui ne se détectent pas au même endroit. La réponse **tarde** : on affiche « Chargement… » et on désactive le bouton, pour éviter un double envoi. L'API **refuse** : `response.ok` est faux, et son corps explique pourquoi. La réponse **n'arrive pas** au script (serveur arrêté, réseau coupé, ou réponse retenue par le navigateur faute d'en-têtes CORS) : `fetch` rejette avec un `TypeError`.

```scene
lesson: assets/front.scene.json
step: states
```

Une petite fonction regroupe ces règles, pour ne pas les répéter à chaque appel ; l'appelant n'a plus qu'un `try` / `catch` :

```javascript
async function request(path, options = {}) {
  const response = await fetch(API + path, options);   // rejette si l'API est injoignable
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.error ?? `erreur HTTP ${response.status}`);
  }
  return response.status === 204 ? null : response.json();
}

statusLine.textContent = 'Chargement…';
try {
  const loans = await request('/loans');
  render(loans);
  statusLine.textContent = '';
} catch (err) {
  statusLine.textContent = `Impossible de charger les emprunts : ${err.message}`;
}
```

Le message s'écrit dans la page, dans un élément qui porte `role="status"` (un lecteur d'écran l'annonce), plutôt que dans la seule console, que l'utilisateur ne voit pas.

Voici une vraie page qui suit ces règles, servie sur le port 3053 et branchée sur l'API des emprunts du port 3052, dans ses trois moments :

```gallery
- src: assets/page-loading.png
  caption: "Chargement : la ligne d'état affiche « Chargement des emprunts… » tant que la réponse n'est pas arrivée (l'API est ralentie exprès de 2,5 secondes)."
- src: assets/page-list.png
  caption: "Liste : la réponse est arrivée, response.ok est vrai ; le tableau affiche les quatre emprunts et la ligne d'état est vidée. Les emprunts en retard ont une barre rouge."
- src: assets/page-error.png
  caption: "Erreur : l'API est arrêtée, fetch rejette avec un TypeError (« Failed to fetch ») ; le catch écrit le message dans la ligne d'état, en rouge, et le tableau reste vide."
```

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "Appeler une API depuis une page"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "L'API répond 404 à `fetch(API + \"/loans/99\")`. Que se passe-t-il, sans autre code ?"
    answers:
      - "La promesse de fetch est rejetée, le catch s'exécute"
      - "La promesse est tenue avec une réponse dont ok vaut false : c'est au code de le tester"
      - "Le navigateur affiche une page 404"
    correct: 2
    explanation: "fetch ne rejette que si la réponse n'arrive pas au script : une erreur réseau, ou une réponse que le navigateur retient faute d'en-têtes CORS. Un 404 est une réponse."
  - prompt: "Un POST part avec `body: JSON.stringify(loan)` mais sans `headers`, et l'API répond 400. Que manque-t-il ?"
    answers:
      - "L'en-tête Content-Type: application/json"
      - "L'option mode: 'cors'"
      - "Un second JSON.stringify"
    correct: 1
    explanation: "Sans Content-Type, le corps est annoncé en text/plain, et l'API ne le lit pas comme du JSON."
  - prompt: "Après `DELETE /loans/3`, le code appelle `await response.json()` et lève une erreur, alors que l'emprunt est bien supprimé. Pourquoi ?"
    answers:
      - "Parce que DELETE ne renvoie jamais de réponse"
      - "Parce que la réponse est un 204 No Content, sans corps à lire"
      - "Parce que l'emprunt n'existait pas"
    correct: 2
    explanation: "Un 204 n'a pas de corps : on teste le statut avant de lire."
```

## Récap

- `fetch(url, { method, headers, body })` : le verbe, les en-têtes et un corps **texte**, préparé avec `JSON.stringify` et annoncé par **`Content-Type: application/json`**.
- `fetch` ne rejette pas sur un 4xx ou un 5xx : testez **`response.ok`**, et lisez le corps d'erreur pour afficher le message de l'API.
- `PUT` envoie l'objet **complet** ; gardez ce que l'API renvoie. Un **204** n'a pas de corps : pas de `response.json()`.
- Trois états à montrer dans la page : **chargement** (et bouton désactivé), **refus** de l'API (`ok` faux), **API injoignable** (`fetch` rejette : `catch`).

📖 [Utiliser fetch : fournir des options (MDN)](https://developer.mozilla.org/fr/docs/Web/API/Fetch_API/Using_Fetch) · [Response.ok (MDN)](https://developer.mozilla.org/fr/docs/Web/API/Response/ok) · [FormData (MDN)](https://developer.mozilla.org/fr/docs/Web/API/FormData)

Pour l'écrire sur votre machine, contre une vraie API : [Un front sans framework branché sur une API](https://byte-layers.com/fr/labs/vanilla-front-lab).

```ack
J'ai compris
```
