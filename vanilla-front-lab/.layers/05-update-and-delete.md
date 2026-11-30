---
title: "05 - Marquer rendu, supprimer"
description: "Ajouter à chaque ligne une case « Rendu » qui envoie un PUT de l'emprunt complet, et un bouton Supprimer qui demande confirmation puis envoie un DELETE ; mettre à jour la liste locale avec la réponse de l'API."
---

Chaque ligne du tableau reçoit deux commandes : une case à cocher **Rendu**, et un bouton **Supprimer**. Les deux suivent le même schéma : une requête à l'API, puis la mise à jour de la variable `loans` avec ce qu'elle a répondu, et `render()`.

## 05.1 - Une case Rendu et un bouton Supprimer

<!-- goal: implement, connect -->

L'API attend un `PUT` de l'emprunt **complet** : `title`, `borrower`, `dueDate` et `returned`, sans l'`id`, qui est dans l'adresse. La décomposition `const { id, ...fields } = loan` sépare l'identifiant du reste.

| Commande | Requête | Ensuite |
|---|---|---|
| case **Rendu** (`change`) | `PUT /loans/:id` avec `{ ...fields, returned: !loan.returned }` | remplacer l'emprunt dans `loans` par celui que rend l'API |
| bouton **Supprimer** (`click`) | `confirm(…)` d'abord, puis `DELETE /loans/:id` | retirer l'emprunt de `loans` |

🚧 **À écrire** : dans `render()` de `front/app.js`, ajoutez à chaque ligne, après les trois cellules de texte, une cellule avec une case à cocher (`input`, `type = 'checkbox'`, cochée si `loan.returned`) qui appelle `toggleReturned(loan)` à son `change`, et une cellule avec un bouton `Supprimer` qui appelle `deleteLoan(loan)` à son `click`. Ajoutez aussi la classe `returned` à la ligne d'un emprunt rendu : `style.css` la grise. Puis écrivez les deux fonctions `toggleReturned(loan)` et `deleteLoan(loan)`, avant l'appel final à `loadLoans()`. En cas d'erreur, chacune affiche `Modification refusée : …` ou `Suppression refusée : …`.

📖 [MDN : l'affectation par décomposition, le reste](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Operators/Destructuring#syntaxe_du_«_reste_»_et_décomposition_dun_objet) · [MDN : `Window.confirm`](https://developer.mozilla.org/fr/docs/Web/API/Window/confirm) · [MDN : `Array.prototype.map`](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Array/map)

```hint
Remplacer dans la liste : `loans = loans.map((l) => (l.id === id ? updated : l));`. Retirer : `loans = loans.filter((l) => l.id !== loan.id);`. Dans `toggleReturned`, appelez `render()` aussi en cas d'erreur : la case doit revenir à l'état connu de l'API.
```

Rechargez la page, cochez « Rendu » sur un emprunt : la ligne grise, et le terminal de l'API affiche `OPTIONS /loans/2` puis `PUT /loans/2`. Rechargez encore : la case est toujours cochée, l'API l'a enregistré. Supprimez l'emprunt que vous avez ajouté à l'étape précédente.

```gallery
- src: assets/front-network.png
  caption: "L'onglet Réseau après un ajout et une modification : chaque POST et chaque PUT est précédé de sa pré-vérification (preflight, 204)."
```

```verify
F=~/byte-layers/node/front-vanilla/front/app.js
[ -f "$F" ] || { echo "front/app.js n'existe pas encore."; exit 1; }
E=$(node --check "$F" 2>&1) || { echo "front/app.js contient une erreur de syntaxe :"; echo "$E" | head -n 5; exit 1; }
K=~/byte-layers/node/courses-node/vanilla-front-lab/kit/checks/front-check.mjs
[ -f "$K" ] || { echo "Le contrôle est dans le clone du cours, ~/byte-layers/node/courses-node, qui manque : reprenez l'étape 01.1."; exit 1; }
R=$(node "$K" 05) || { echo "$R"; exit 1; }
echo "Chaque ligne sait se marquer rendue et se supprimer."
```

````solution
`front/app.js`, la nouvelle `render` :

```javascript
function render() {
  tbody.replaceChildren();
  for (const loan of loans) {
    const row = document.createElement('tr');
    if (loan.returned) row.classList.add('returned');

    for (const text of [loan.title, loan.borrower, loan.dueDate]) {
      const cell = document.createElement('td');
      cell.textContent = text;
      row.append(cell);
    }

    const returnedCell = document.createElement('td');
    const box = document.createElement('input');
    box.type = 'checkbox';
    box.checked = loan.returned;
    box.addEventListener('change', () => toggleReturned(loan));
    returnedCell.append(box);

    const actionCell = document.createElement('td');
    const del = document.createElement('button');
    del.type = 'button';
    del.textContent = 'Supprimer';
    del.addEventListener('click', () => deleteLoan(loan));
    actionCell.append(del);

    row.append(returnedCell, actionCell);
    tbody.append(row);
  }
}
```

`front/app.js`, les deux fonctions, avant `loadLoans();` :

```javascript
async function toggleReturned(loan) {
  const { id, ...fields } = loan;
  try {
    const updated = await request(`/loans/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...fields, returned: !loan.returned }),
    });
    loans = loans.map((l) => (l.id === id ? updated : l));
    showStatus('');
  } catch (err) {
    showStatus(`Modification refusée : ${err.message}`, 'error');
  }
  render();
}

async function deleteLoan(loan) {
  if (!confirm(`Supprimer l'emprunt de « ${loan.title} » ?`)) return;
  try {
    await request(`/loans/${loan.id}`, { method: 'DELETE' });
    loans = loans.filter((l) => l.id !== loan.id);
    render();
    showStatus('');
  } catch (err) {
    showStatus(`Suppression refusée : ${err.message}`, 'error');
  }
}
```

Le fichier complet de cette étape est dans le kit que vous avez cloné ; cette commande le copie à la place du vôtre :

```bash
cp ~/byte-layers/node/courses-node/vanilla-front-lab/kit/solutions/05/front/app.js ~/byte-layers/node/front-vanilla/front/app.js
```
````
