---
title: "02 - Afficher la liste, et déboguer l'erreur CORS"
description: "Écrire le premier fetch du front et l'affichage du tableau, constater que le navigateur bloque la réponse, lire l'erreur CORS dans la console et l'onglet Réseau des DevTools, puis autoriser l'origine du front dans l'API."
---

Le front a un premier travail : lire `GET /loans` et remplir le tableau. Le code tient en vingt lignes ; ce qui suit, en revanche, est le moment le plus courant de la vie d'un front : **ça ne marche pas, et c'est le navigateur qui dit pourquoi**.

## 02.1 - Le premier fetch, et le tableau

<!-- goal: implement -->

Le tableau se remplit en deux temps, séparés en deux fonctions : `loadLoans()` va chercher les données et les range dans une variable `loans` ; `render()` reconstruit les lignes à partir de `loans`. Les étapes suivantes modifieront `loans` (un ajout, une suppression) et rappelleront `render()`, sans recharger la liste.

| Outil | Rôle |
|---|---|
| `fetch(url)` | envoie la requête ; rend une promesse de `Response` |
| `response.json()` | lit le corps et le convertit ; rend une promesse |
| `tbody.replaceChildren()` | vide le corps du tableau, avant de le reconstruire |
| `document.createElement('tr')`, `cell.textContent = …`, `row.append(cell)` | créer une ligne et ses cellules ; `textContent` insère du texte, jamais du HTML |

🚧 **À écrire** : créez `front/app.js` avec le squelette suivant, et complétez les `TODO`.

```javascript
const API = 'http://localhost:3052';

const tbody = document.querySelector('#loans');

let loans = [];

function render() {
  tbody.replaceChildren();
  for (const loan of loans) {
    // TODO : une ligne tr, avec trois cellules td : title, borrower, dueDate
  }
}

async function loadLoans() {
  // TODO : fetch de `${API}/loans`, lire le JSON dans loans, puis render()
}

loadLoans();
```

📖 [MDN : utiliser `fetch`](https://developer.mozilla.org/fr/docs/Web/API/Fetch_API/Using_Fetch#effectuer_une_requête) · [MDN : `Element.replaceChildren`](https://developer.mozilla.org/fr/docs/Web/API/Element/replaceChildren) · [MDN : `Node.textContent`](https://developer.mozilla.org/fr/docs/Web/API/Node/textContent)

```hint
Dans la boucle : `const row = document.createElement('tr');`, puis une boucle `for (const text of [loan.title, loan.borrower, loan.dueDate])` qui crée chaque `td`, et `tbody.append(row)`. Dans `loadLoans` : `` const response = await fetch(`${API}/loans`); loans = await response.json(); render(); ``.
```

Rechargez [http://localhost:3053](http://localhost:3053). Le tableau reste **vide**. Pourtant le terminal de l'API affiche `GET /loans` : la requête est bien arrivée.

Les contrôles de ce lab **exécutent** votre `app.js` dans une page simulée, avec la bibliothèque **jsdom**, qu'ils installent le temps du contrôle dans un dossier temporaire. La page simulée parle à une copie de l'API du kit, lancée sur le port 3059 avec des données temporaires : vos emprunts ne bougent pas. Cette page simulée n'applique pas la règle de CORS du navigateur ; c'est pourquoi le contrôle passe alors que votre tableau reste vide. La section suivante règle CORS pour le vrai navigateur.

```verify
F=~/byte-layers/node/front-vanilla/front/app.js
[ -f "$F" ] || { echo "front/app.js n'existe pas encore."; exit 1; }
E=$(node --check "$F" 2>&1) || { echo "front/app.js contient une erreur de syntaxe :"; echo "$E" | head -n 5; exit 1; }
K=~/byte-layers/node/courses-node/vanilla-front-lab/kit/checks/front-check.mjs
[ -f "$K" ] || { echo "Le contrôle est dans le clone du cours, ~/byte-layers/node/courses-node, qui manque : reprenez l'étape 01.1."; exit 1; }
R=$(node "$K" 02) || { echo "$R"; exit 1; }
echo "La page simulée affiche les emprunts de l'API, une ligne par emprunt."
```

````solution
`front/app.js` :

```javascript
const API = 'http://localhost:3052';

const tbody = document.querySelector('#loans');

let loans = [];

function render() {
  tbody.replaceChildren();
  for (const loan of loans) {
    const row = document.createElement('tr');
    for (const text of [loan.title, loan.borrower, loan.dueDate]) {
      const cell = document.createElement('td');
      cell.textContent = text;
      row.append(cell);
    }
    tbody.append(row);
  }
}

async function loadLoans() {
  const response = await fetch(`${API}/loans`);
  loans = await response.json();
  render();
}

loadLoans();
```

Le fichier complet de cette étape est dans le kit que vous avez cloné ; cette commande le copie à la place du vôtre :

```bash
cp ~/byte-layers/node/courses-node/vanilla-front-lab/kit/solutions/02/front/app.js ~/byte-layers/node/front-vanilla/front/app.js
```
````

## 02.2 - Lire l'erreur dans les DevTools, et la corriger

<!-- goal: debug, connect, run -->

Ouvrez les **outils de développement** du navigateur (F12, ou Cmd+Option+I sur macOS), onglet **Console**. L'erreur y est, en rouge :

```text
Access to fetch at 'http://localhost:3052/loans' from origin 'http://localhost:3053' has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present on the requested resource.
```

Lisez-la morceau par morceau : la page vient de l'**origine** `http://localhost:3053` ; elle a demandé `http://localhost:3052`, une autre origine (le port compte) ; la réponse n'a pas d'en-tête `Access-Control-Allow-Origin` ; le navigateur a donc **caché la réponse** au JavaScript. Passez à l'onglet **Réseau** (Network) et cliquez la requête `loans` : son statut est `200`, la réponse est partie, mais la colonne d'état dit `CORS error`. Ce n'est pas l'API qui refuse : c'est le navigateur qui protège l'utilisateur, et c'est **l'API** qui doit dire quelles origines ont le droit de lire.

```gallery
- src: assets/cors-console.png
  caption: "La console de Chrome : la requête du port 3053 vers le port 3052 est bloquée, faute d'en-tête Access-Control-Allow-Origin."
```

L'API du kit sait envoyer cet en-tête : elle lit l'origine autorisée dans la variable `CORS_ORIGIN`, et `npm start` charge un fichier `.env` s'il existe (`node --env-file-if-exists=.env`). Ouvrez le modèle, `api/.env.example` : un fichier `.env` a une variable par ligne, `NOM=valeur`, et des commentaires qui commencent par `#`.

🚧 **À écrire** : créez `api/.env`, avec une ligne qui donne à `CORS_ORIGIN` l'origine exacte du front, sans barre finale. Les variables ne sont lues qu'au démarrage : dans le terminal de l'API, **arrêtez-la** avec Ctrl+C, et relancez `npm start`. Le terminal affiche maintenant `CORS : http://localhost:3053`.

Rechargez la page : les quatre emprunts s'affichent. Dans l'onglet Réseau, la réponse de `loans` porte l'en-tête `Access-Control-Allow-Origin: http://localhost:3053`.

📖 [MDN : CORS, les requêtes simples](https://developer.mozilla.org/fr/docs/Web/HTTP/Guides/CORS#requêtes_simples) · [Chrome : inspecter l'activité réseau](https://developer.chrome.com/docs/devtools/network?hl=fr)

```verify
cd ~/byte-layers/node/front-vanilla/api 2>/dev/null || { echo "Le dossier ~/byte-layers/node/front-vanilla/api n'existe pas : reprenez l'étape 01."; exit 1; }
[ -f .env ] || { echo "Le fichier api/.env n'existe pas : copiez api/.env.example en api/.env."; exit 1; }
grep -q '^CORS_ORIGIN=http://localhost:3053$' .env || { echo "Le fichier .env ne contient pas exactement CORS_ORIGIN=http://localhost:3053."; exit 1; }
T=$(mktemp -d)
PORT=3059 LOANS_FILE="$T/loans.json" node --env-file-if-exists=.env src/server.js > "$T/log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null; rm -rf "$T"' EXIT
B=http://localhost:3059
for i in $(seq 1 25); do curl -s -o /dev/null "$B/health" && break; sleep 0.2; done
curl -s -o /dev/null "$B/health" || { echo "L'API du kit ne démarre pas (le contrôle lance sa propre copie sur le port 3059) :"; tail -n 5 "$T/log"; exit 1; }
A=$(curl -s -D - -o /dev/null "$B/loans" -H "Origin: http://localhost:3053" | tr -d '\r' | grep -i '^access-control-allow-origin:' | cut -d' ' -f2)
[ "$A" = "http://localhost:3053" ] || { echo "L'API, lancée avec votre .env, n'envoie pas Access-Control-Allow-Origin: http://localhost:3053."; exit 1; }
echo "Lancée avec votre .env, l'API autorise l'origine du front. Pensez à arrêter et relancer la vôtre, sur le port 3052."
```

````solution
Le fichier `api/.env` tient en une ligne, `CORS_ORIGIN=http://localhost:3053`. Pour l'écrire par une commande :

```bash
printf 'CORS_ORIGIN=http://localhost:3053\n' > ~/byte-layers/node/front-vanilla/api/.env
```
````
