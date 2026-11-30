---
title: "04 - Ajouter un emprunt avec le formulaire"
description: "Intercepter l'envoi du formulaire, lire ses champs avec FormData, envoyer un POST avec un corps JSON et l'en-tête Content-Type, désactiver le bouton pendant l'envoi, puis afficher l'emprunt créé ou les erreurs de validation de l'API ; observer la pré-vérification CORS."
---

Le formulaire de la page a trois champs et un bouton **Ajouter**. Sans JavaScript, l'envoyer recharge la page. Vous allez prendre la main : lire les champs, envoyer un `POST` à l'API, et montrer le résultat sans recharger.

## 04.1 - Le POST du formulaire

<!-- goal: implement, connect -->

| Outil | Rôle |
|---|---|
| `form.addEventListener('submit', async (event) => …)` | appelé quand on clique **Ajouter** ou qu'on tape Entrée |
| `event.preventDefault()` | empêche l'envoi classique, qui rechargerait la page |
| `Object.fromEntries(new FormData(form))` | un objet `{ title, borrower, dueDate }` à partir des champs, par leur attribut `name` |
| les options de `request` : `method`, `headers`, `body` | le verbe, les en-têtes (dont `Content-Type`, sans lequel l'API ne lirait pas le corps), et le corps, une chaîne faite par `JSON.stringify` |
| `button.disabled = true`, puis `false` dans un `finally` | empêche un double envoi pendant que la requête est en route |

Le champ « À rendre le » est un `<input type="date">` : quel que soit l'affichage (`15/12/2026` en français), sa valeur est au format `2026-12-15`, celui qu'attend l'API.

🚧 **À écrire** : dans `front/app.js`, ajoutez `const form = document.querySelector('#loan-form');` avec les autres constantes, puis un écouteur `submit` sur le formulaire, juste avant l'appel final à `loadLoans()`. Il envoie le `POST` ; en cas de succès, il ajoute l'emprunt rendu par l'API à `loans`, appelle `render()`, vide le formulaire avec `form.reset()` et affiche `Emprunt n° … ajouté.` ; en cas d'erreur, il affiche `Emprunt refusé : ` et le message, avec la classe `error`.

📖 [MDN : `FormData`](https://developer.mozilla.org/fr/docs/Web/API/FormData) · [MDN : envoyer des données JSON avec `fetch`](https://developer.mozilla.org/fr/docs/Web/API/Fetch_API/Using_Fetch#définir_un_corps_de_requête) · [MDN : `Event.preventDefault`](https://developer.mozilla.org/fr/docs/Web/API/Event/preventDefault)

```hint
La structure : `form.addEventListener('submit', async (event) => { event.preventDefault(); const data = …; const button = form.querySelector('button'); button.disabled = true; try { … } catch (err) { … } finally { button.disabled = false; } });`. L'emprunt créé est ce que rend `await request(…)` : il a son `id`. L'appel : `request('/loans', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })`.
```

Rechargez la page, et cliquez **Ajouter** sans rien remplir : la ligne d'état affiche, en rouge, `Emprunt refusé : title : le titre est obligatoire, borrower : l'emprunteur est obligatoire, dueDate : la date doit être au format AAAA-MM-JJ`. La console des DevTools signale le `400` ; c'est votre code qui le transforme en message lisible. Remplissez ensuite les trois champs, par exemple « Le Petit Prince », « Nora » et une date passée : la ligne s'ajoute au tableau.

```gallery
- src: assets/front-invalid.png
  caption: "Un envoi vide : l'API répond 400, la console le signale, et la ligne d'état affiche les messages de validation de l'API."
```

Dans l'onglet **Réseau**, l'ajout réussi montre **deux** requêtes `loans` : une `OPTIONS` (type `preflight`) qui répond `204`, puis le `POST` qui répond `201`. Un `POST` avec `Content-Type: application/json` n'est pas une requête « simple » : le navigateur demande d'abord à l'API si l'origine du front a le droit de l'envoyer, c'est la **pré-vérification**.

📖 [MDN : CORS, les requêtes de pré-vérification](https://developer.mozilla.org/fr/docs/Web/HTTP/Guides/CORS#requêtes_préliminaires)

```verify
F=~/byte-layers/node/front-vanilla/front/app.js
[ -f "$F" ] || { echo "front/app.js n'existe pas encore."; exit 1; }
E=$(node --check "$F" 2>&1) || { echo "front/app.js contient une erreur de syntaxe :"; echo "$E" | head -n 5; exit 1; }
K=~/byte-layers/node/courses-node/vanilla-front-lab/kit/checks/front-check.mjs
[ -f "$K" ] || { echo "Le contrôle est dans le clone du cours, ~/byte-layers/node/courses-node, qui manque : reprenez l'étape 01.1."; exit 1; }
R=$(node "$K" 04) || { echo "$R"; exit 1; }
echo "Le formulaire envoie un POST JSON, et l'API accepte sa pré-vérification."
```

````solution
`front/app.js`, la constante, sous `statusLine` :

```javascript
const form = document.querySelector('#loan-form');
```

`front/app.js`, l'écouteur, avant `loadLoans();` :

```javascript
form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(form));
  const button = form.querySelector('button');
  button.disabled = true;
  try {
    const loan = await request('/loans', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    loans.push(loan);
    render();
    form.reset();
    showStatus(`Emprunt n° ${loan.id} ajouté.`);
  } catch (err) {
    showStatus(`Emprunt refusé : ${err.message}`, 'error');
  } finally {
    button.disabled = false;
  }
});
```

Le fichier complet de cette étape est dans le kit que vous avez cloné ; cette commande le copie à la place du vôtre :

```bash
cp ~/byte-layers/node/courses-node/vanilla-front-lab/kit/solutions/04/front/app.js ~/byte-layers/node/front-vanilla/front/app.js
```
````
