---
title: "07 - Brancher votre propre API, moins guidé"
description: "Lire aussi le format d'erreur de NestJS dans la fonction request, puis brancher l'API écrite dans le lab Express ou NestJS à la place de celle du kit. Moins guidé : la consigne dit quoi, à vous de dire comment."
---

Le front a été écrit pour l'API du kit. Cette étape le branche sur une autre, peut-être celle que vous avez écrite vous-même. Elle est **moins guidée**, comme la précédente.

## 07.1 - Lire un autre format d'erreur, et brancher votre API

<!-- goal: connect, debug -->

Le front ne dépend que de l'adresse `API` et du format des réponses. Si vous avez fait le lab [Une API CRUD avec Express, brique par brique](https://byte-layers.com/fr/labs/express-api-lab) (port 3050) ou [La même API avec NestJS](https://byte-layers.com/fr/labs/nestjs-api-lab) (port 3051), les deux autorisent déjà l'origine `http://localhost:3053`.

Les erreurs de validation n'ont pas la même forme partout. L'API du kit et l'API Express répondent `{ "error", "issues": [{ "field", "message" }] }` ; NestJS répond `{ "message": ["le titre est obligatoire", …], "error": "Bad Request", "statusCode": 400 }`, où `message` est un tableau pour la validation et une chaîne pour un `404`.

🚧 **À écrire** : dans la fonction `request` de `front/app.js`, lisez aussi `body.message`, tableau ou chaîne, et utilisez-le s'il n'y a pas d'`issues`, avant `body.error`. Puis, si vous avez l'une des deux API, lancez-la (`npm run dev` dans `~/byte-layers/node/loans-express`, ou `npm run start:dev` dans `~/byte-layers/node/loans-nest`), changez la constante `API` pour son port, rechargez la page et refaites un envoi vide. Remettez ensuite `http://localhost:3052`.

📖 [MDN : `Array.prototype.flat`](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Array/flat)

```hint
`[body.message].flat()` rend un tableau dans les deux cas : `['x']` devient `['x']`, et `[['a', 'b']]` devient `['a', 'b']`. `.filter(Boolean)` retire un `undefined`.
```

Avec l'API NestJS, l'envoi vide affiche `Emprunt refusé : le titre est obligatoire, l'emprunteur est obligatoire, la date doit être au format AAAA-MM-JJ`. Les emprunts affichés sont ceux de votre API, dans son propre fichier `data/loans.json`.

```verify
F=~/byte-layers/node/front-vanilla/front/app.js
[ -f "$F" ] || { echo "front/app.js n'existe pas encore."; exit 1; }
E=$(node --check "$F" 2>&1) || { echo "front/app.js contient une erreur de syntaxe :"; echo "$E" | head -n 5; exit 1; }
K=~/byte-layers/node/courses-node/vanilla-front-lab/kit/checks/front-check.mjs
[ -f "$K" ] || { echo "Le contrôle est dans le clone du cours, ~/byte-layers/node/courses-node, qui manque : reprenez l'étape 01.1."; exit 1; }
R=$(node "$K" 07) || { echo "$R"; exit 1; }
echo "Le front lit les deux formats d'erreur, et pointe sur l'API du kit."
```

````solution
`front/app.js`, dans `request` :

```javascript
    const details = (body.issues ?? []).map((i) => `${i.field} : ${i.message}`).join(', ');
    const nest = [body.message].flat().filter(Boolean).join(', ');
    throw new Error(details || nest || body.error || `erreur HTTP ${response.status}`);
```

Le fichier complet de cette étape est dans le kit que vous avez cloné ; cette commande le copie à la place du vôtre :

```bash
cp ~/byte-layers/node/courses-node/vanilla-front-lab/kit/solutions/07/front/app.js ~/byte-layers/node/front-vanilla/front/app.js
```
````
