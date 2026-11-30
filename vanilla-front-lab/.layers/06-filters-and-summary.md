---
title: "06 - Filtrer et résumer, moins guidé"
description: "Faire marcher les onglets Tous, En cours, En retard et Rendus, marquer les emprunts en retard et écrire le résumé, sans nouvelle requête. Moins guidé : la consigne dit quoi, à vous de dire comment."
---

Le front parle à l'API dans les quatre verbes. Il reste à exploiter les données déjà chargées : filtrer et compter, **sans nouvelle requête**, puisque `loans` contient tout. Cette étape est **moins guidée** : vous avez déjà écrit chaque sorte de code qu'elle demande.

## 06.1 - Les onglets, les retards et le résumé

<!-- goal: implement -->

🚧 **À écrire** : dans `front/app.js`,

1. une fonction `isLate(loan)` : vrai si l'emprunt n'est pas rendu et que sa date `dueDate` est passée. Les dates `AAAA-MM-JJ` se comparent comme des chaînes ; la date du jour, dans ce format : `new Date().toISOString().slice(0, 10)`. Attention, `toISOString` donne la date **UTC** : en France, entre minuit et 1 h (2 h l'été), c'est encore la veille. `new Date().toLocaleDateString('sv-SE')` donne la date locale dans le même format ; les deux sont acceptées ;
2. une variable `filter`, qui vaut `'all'` au départ, et une fonction `visible(loan)` qui dit si l'emprunt passe le filtre : `all` tout, `current` les non rendus, `late` les retards, `returned` les rendus ;
3. dans `render()`, ne parcourir que `loans.filter(visible)`, ajouter la classe `late` aux lignes en retard, et écrire dans `#summary` : `5 emprunt(s), dont 2 en retard`, compté sur **tous** les emprunts, pas seulement les visibles ;
4. un écouteur `click` sur chaque bouton `[data-filter]` : il règle `filter` d'après `tab.dataset.filter`, met `aria-pressed` à `"true"` sur l'onglet cliqué et `"false"` sur les autres (le style suit cet attribut), puis appelle `render()`.

📖 [MDN : `HTMLElement.dataset`](https://developer.mozilla.org/fr/docs/Web/API/HTMLElement/dataset) · [MDN : l'attribut `aria-pressed`](https://developer.mozilla.org/fr/docs/Web/Accessibility/ARIA/Reference/Attributes/aria-pressed) · [MDN : `Array.prototype.filter`](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Array/filter)

```hint
`const tabs = document.querySelectorAll('[data-filter]');`, puis `for (const tab of tabs) tab.addEventListener('click', () => { … for (const t of tabs) t.setAttribute('aria-pressed', String(t === tab)); render(); });`. Le résumé : `loans.filter(isLate).length`.
```

Rechargez la page : les deux emprunts en retard ont leur barre rouge, et le résumé compte les emprunts. Cliquez **En retard**, puis **Rendus** : le tableau change sans requête, l'onglet Réseau reste vide.

```verify
F=~/byte-layers/node/front-vanilla/front/app.js
[ -f "$F" ] || { echo "front/app.js n'existe pas encore."; exit 1; }
E=$(node --check "$F" 2>&1) || { echo "front/app.js contient une erreur de syntaxe :"; echo "$E" | head -n 5; exit 1; }
K=~/byte-layers/node/courses-node/vanilla-front-lab/kit/checks/front-check.mjs
[ -f "$K" ] || { echo "Le contrôle est dans le clone du cours, ~/byte-layers/node/courses-node, qui manque : reprenez l'étape 01.1."; exit 1; }
R=$(node "$K" 06) || { echo "$R"; exit 1; }
echo "Les onglets filtrent, les retards sont marqués, le résumé compte."
```

````solution
`front/app.js`, les constantes et variables :

```javascript
const summary = document.querySelector('#summary');
const form = document.querySelector('#loan-form');
const tabs = document.querySelectorAll('[data-filter]');

let loans = [];
let filter = 'all';
```

`front/app.js`, les deux fonctions, avant `render` :

```javascript
function isLate(loan) {
  const today = new Date().toISOString().slice(0, 10);
  return !loan.returned && loan.dueDate < today;
}

function visible(loan) {
  if (filter === 'current') return !loan.returned;
  if (filter === 'late') return isLate(loan);
  if (filter === 'returned') return loan.returned;
  return true;
}
```

`front/app.js`, dans `render`, le début de la boucle :

```javascript
  for (const loan of loans.filter(visible)) {
    const row = document.createElement('tr');
    if (isLate(loan)) row.classList.add('late');
```

`front/app.js`, la fin de `render` :

```javascript
  const late = loans.filter(isLate).length;
  summary.textContent = `${loans.length} emprunt(s), dont ${late} en retard`;
}
```

`front/app.js`, les onglets, avant `loadLoans();` :

```javascript
for (const tab of tabs) {
  tab.addEventListener('click', () => {
    filter = tab.dataset.filter;
    for (const t of tabs) t.setAttribute('aria-pressed', String(t === tab));
    render();
  });
}
```

Le fichier complet de cette étape est dans le kit que vous avez cloné ; cette commande le copie à la place du vôtre :

```bash
cp ~/byte-layers/node/courses-node/vanilla-front-lab/kit/solutions/06/front/app.js ~/byte-layers/node/front-vanilla/front/app.js
```
````
