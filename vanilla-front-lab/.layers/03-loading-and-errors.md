---
title: "03 - Montrer le chargement et les erreurs"
description: "Afficher « Chargement… » pendant la requête, écrire une fonction request() qui lève une erreur pour un statut HTTP en échec, et afficher les erreurs dans la ligne d'état ; essayer avec une API lente puis arrêtée."
---

Sur votre machine, l'API répond en quelques millisecondes et ne tombe jamais. Chez un vrai utilisateur, le réseau est lent, et le serveur peut être arrêté ou répondre une erreur. Une page qui ne montre rien pendant ces moments-là semble cassée. Cette étape ajoute deux **états** : le chargement, et l'erreur.

## 03.1 - Un état de chargement et une fonction request

<!-- goal: implement -->

Un piège d'abord : **`fetch` ne lève pas d'erreur pour un statut 400 ou 500**. Sa promesse n'est rejetée que si la requête n'a pas pu partir ou revenir : serveur arrêté, réseau coupé, réponse bloquée par CORS. Pour un `404`, `fetch` réussit, et c'est `response.ok` (vrai pour un statut de 200 à 299) qui dit si la réponse est un succès. On écrit donc une fois pour toutes une fonction `request(path, options)` qui fait le `fetch`, lève une erreur lisible si `response.ok` est faux, et rend le JSON sinon. Les étapes suivantes l'appelleront pour chaque requête.

Le message d'erreur se construit à partir du corps que l'API renvoie pour un `400` : `{ "error": "Données invalides", "issues": [{ "field": "title", "message": "le titre est obligatoire" }] }`.

🚧 **À écrire** : dans `front/app.js`, ajoutez sous les constantes :

- `const statusLine = document.querySelector('#status');` et une fonction `showStatus(message, kind = '')` qui écrit le message dans `statusLine.textContent` et la classe `kind` dans `statusLine.className` (`'loading'` ou `'error'`, déjà mises en forme par `style.css`) ;
- la fonction `request(path, options = {})` du squelette ci-dessous, à compléter.

Puis réécrivez `loadLoans()` : afficher `Chargement des emprunts…` avec la classe `loading`, appeler `request('/loans')` dans un `try`, effacer la ligne d'état en cas de succès, et en cas d'erreur (`catch`) afficher `Impossible de charger les emprunts : ` suivi du message, avec la classe `error`.

```javascript
async function request(path, options = {}) {
  const response = await fetch(API + path, options);
  if (!response.ok) {
    // TODO : lire le corps JSON (un corps illisible donne {} : .catch(() => ({})))
    // TODO : construire les détails à partir de body.issues : « champ : message », séparés par des virgules
    // TODO : lever une Error avec les détails, sinon body.error, sinon `erreur HTTP ${response.status}`
  }
  return response.status === 204 ? null : response.json();
}
```

Le `204` d'un `DELETE` n'a pas de corps : `response.json()` échouerait, d'où la dernière ligne.

📖 [MDN : `Response.ok`](https://developer.mozilla.org/fr/docs/Web/API/Response/ok) · [MDN : vérifier que la requête a réussi](https://developer.mozilla.org/fr/docs/Web/API/Fetch_API/Using_Fetch#vérifier_le_statut_de_la_réponse) · [MDN : `try...catch`](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Statements/try...catch)

```hint
Les détails : `` (body.issues ?? []).map((i) => `${i.field} : ${i.message}`).join(', ') ``. L'erreur : `throw new Error(details || body.error || …)` : `||` passe à la valeur suivante si la précédente est une chaîne vide ou `undefined`.
```

```verify
F=~/byte-layers/node/front-vanilla/front/app.js
[ -f "$F" ] || { echo "front/app.js n'existe pas encore."; exit 1; }
E=$(node --check "$F" 2>&1) || { echo "front/app.js contient une erreur de syntaxe :"; echo "$E" | head -n 5; exit 1; }
K=~/byte-layers/node/courses-node/vanilla-front-lab/kit/checks/front-check.mjs
[ -f "$K" ] || { echo "Le contrôle est dans le clone du cours, ~/byte-layers/node/courses-node, qui manque : reprenez l'étape 01.1."; exit 1; }
R=$(node "$K" 03) || { echo "$R"; exit 1; }
echo "Le front montre le chargement et les erreurs."
```

````solution
`front/app.js`, les ajouts sous `tbody` :

```javascript
const statusLine = document.querySelector('#status');

let loans = [];

function showStatus(message, kind = '') {
  statusLine.textContent = message;
  statusLine.className = kind;
}

async function request(path, options = {}) {
  const response = await fetch(API + path, options);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const details = (body.issues ?? []).map((i) => `${i.field} : ${i.message}`).join(', ');
    throw new Error(details || body.error || `erreur HTTP ${response.status}`);
  }
  return response.status === 204 ? null : response.json();
}
```

`front/app.js`, la nouvelle `loadLoans` :

```javascript
async function loadLoans() {
  showStatus('Chargement des emprunts…', 'loading');
  try {
    loans = await request('/loans');
    render();
    showStatus('');
  } catch (err) {
    showStatus(`Impossible de charger les emprunts : ${err.message}`, 'error');
  }
}
```

Le fichier complet de cette étape est dans le kit que vous avez cloné ; cette commande le copie à la place du vôtre :

```bash
cp ~/byte-layers/node/courses-node/vanilla-front-lab/kit/solutions/03/front/app.js ~/byte-layers/node/front-vanilla/front/app.js
```
````

## 03.2 - Essayer avec une API lente, puis arrêtée

Les deux états ne se voient pas sur une API rapide et en marche. Rendez-la lente : dans `api/.env`, ajoutez une ligne `API_DELAY_MS=1500`, puis arrêtez et relancez l'API. Rechargez la page : `Chargement des emprunts…` reste affiché une seconde et demie. Dans l'onglet Réseau des DevTools, la requête `loans` montre cette durée.

Arrêtez maintenant l'API (Ctrl+C) et rechargez la page : `Impossible de charger les emprunts : Failed to fetch`, en rouge. Le message de Chrome est générique, la console en dit plus (`net::ERR_CONNECTION_REFUSED`). Remettez `API_DELAY_MS=0` et relancez l'API.

🧪 **Expérience — sans `response.ok`.** Dans la console des DevTools, tapez `await (await fetch('http://localhost:3052/loans/999')).json()` : la promesse réussit, avec `{error: 'Emprunt introuvable'}`. Sans le test de `response.ok`, un `404` aurait été affiché comme un emprunt.

```acknowledge
J'ai vu le chargement sur une API lente et l'erreur sur une API arrêtée, puis j'ai remis API_DELAY_MS=0
```
