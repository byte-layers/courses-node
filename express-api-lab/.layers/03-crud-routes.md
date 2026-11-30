---
title: "03 - Écrire les cinq routes CRUD avec express.Router"
description: "Ranger les routes de /loans dans un routeur Express, les brancher sur l'application, et répondre les bons codes : 201 et Location à la création, 204 à la suppression, 404 pour un emprunt inconnu ; puis tester chaque route avec curl."
---

Le repository sait lire et écrire les emprunts ; il reste à l'exposer en HTTP. Les cinq routes de `/loans` vont dans un **routeur** à part, `src/loans-router.js` : un mini-application Express qui ne connaît que ses chemins relatifs (`/`, `/:id`), et que `app.js` monte sous le préfixe `/loans`. Le serveur lancé à l'étape 01 tourne toujours : `node --watch` le relance à chaque enregistrement. S'il est arrêté, relancez `npm run dev` dans son terminal.

## 03.1 - Le routeur des emprunts

<!-- goal: implement -->

Deux détails font la différence entre une API qui marche et une API correcte :

| Détail | Pourquoi |
|---|---|
| `Number(req.params.id)` | un paramètre de chemin est toujours une **chaîne** (`"3"`) ; le repository compare avec `===` à des nombres |
| `return res.status(404).json(…)` | le `return` arrête la fonction : sans lui, le code continue et tente une seconde réponse (`Cannot set headers after they are sent`) |

Les deux premières routes, les lectures, sont écrites en entier dans le squelette : elles servent de modèle. Les trois autres sont à vous.

🚧 **À écrire** : créez `src/loans-router.js` avec le squelette suivant, et complétez les trois routes.

```javascript
import { Router } from 'express';
import * as loans from './loans-repository.js';

export const loansRouter = Router();

loansRouter.get('/', async (req, res) => {
  res.json(await loans.findAll());
});

loansRouter.get('/:id', async (req, res) => {
  const loan = await loans.findById(Number(req.params.id));
  if (!loan) return res.status(404).json({ error: 'Emprunt introuvable' });
  res.json(loan);
});

// TODO : POST '/' : créer avec loans.create(req.body), répondre 201,
//        l'en-tête Location avec res.location(`/loans/${…}`), et l'emprunt

// TODO : PUT '/:id' : remplacer avec loans.update(…), 404 si undefined

// TODO : DELETE '/:id' : supprimer avec loans.remove(…), 404 si false,
//        sinon le statut 204 et res.end(), sans corps
```

Branchez ensuite le routeur dans `src/app.js` : importez `loansRouter` depuis `./loans-router.js`, et montez-le avec `app.use('/loans', loansRouter)`, **avant** le middleware final du 404, qui doit rester le dernier.

📖 [`express.Router`](https://expressjs.com/en/5x/api/router/#router) · [`res.location`](https://expressjs.com/en/5x/api/response/#reslocation) · [`res.end`](https://expressjs.com/en/5x/api/response/#resend) · [Monter un routeur : `app.use(chemin, routeur)`](https://expressjs.com/en/guide/routing/#expressrouter)

```hint
Les trois routes reprennent le motif de `GET /:id` : convertir l'identifiant, appeler le repository, tester le résultat. `res.status(201).location(…).json(loan)` s'enchaîne, comme `res.status(204).end()`.
```

Une fois le fichier enregistré, `node --watch` relance l'API : `curl http://localhost:3050/loans` rend `[]`, la liste encore vide. Le contrôle lance sa propre copie de l'API sur le port 3059, avec un fichier de données temporaire, et y joue la vie complète d'un emprunt : création, lecture, remplacement, suppression, puis les `404`.

```verify
cd ~/byte-layers/node/loans-express 2>/dev/null || { echo "Le dossier ~/byte-layers/node/loans-express n'existe pas : reprenez l'étape 01."; exit 1; }
T=$(mktemp -d)
PORT=3059 LOANS_FILE="$T/loans.json" node src/server.js > "$T/log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null; rm -rf "$T"' EXIT
B=http://localhost:3059
for i in $(seq 1 25); do curl -s -o /dev/null "$B/health" && break; sleep 0.2; done
curl -s -o /dev/null "$B/health" || { echo "L'API ne démarre pas (le contrôle lance sa propre copie sur le port 3059) :"; tail -5 "$T/log"; exit 1; }
[ -f src/loans-router.js ] || { echo "src/loans-router.js n'existe pas encore."; exit 1; }
L=$(curl -s -o "$T/list.json" -w '%{http_code}' "$B/loans")
[ "$L" = "200" ] || { echo "GET /loans répond $L : le routeur est-il monté avec app.use('/loans', loansRouter), avant le middleware du 404 ?"; exit 1; }
node -e 'Array.isArray(JSON.parse(require("fs").readFileSync(process.argv[1],"utf8"))) || process.exit(1)' "$T/list.json" || { echo "GET /loans ne rend pas un tableau JSON."; exit 1; }
H=$(curl -s -D - -o "$T/post.json" -X POST "$B/loans" -H "Content-Type: application/json" -d '{"title":"Contrôle","borrower":"verify","dueDate":"2026-12-31","returned":false}' | tr -d '\r')
echo "$H" | head -1 | grep -q ' 201' || { echo "POST /loans répond « $(echo "$H" | head -1) » : on attend 201 Created."; exit 1; }
ID=$(node -p 'JSON.parse(require("fs").readFileSync(process.argv[1],"utf8")).id' "$T/post.json")
echo "$H" | grep -qi "^location: /loans/$ID" || { echo "La réponse 201 n'a pas d'en-tête Location: /loans/$ID : utilisez res.location."; exit 1; }
curl -s "$B/loans/$ID" | grep -q '"Contrôle"' || { echo "GET /loans/$ID ne rend pas l'emprunt créé : avez-vous converti l'id avec Number(…) ?"; exit 1; }
P=$(curl -s -X PUT "$B/loans/$ID" -H "Content-Type: application/json" -d '{"title":"Contrôle","borrower":"verify","dueDate":"2026-12-31","returned":true}')
echo "$P" | grep -q '"returned":true' || { echo "PUT /loans/$ID répond $P : on attend l'emprunt remplacé, avec returned à true."; exit 1; }
D=$(curl -s -o /dev/null -w '%{http_code}' -X DELETE "$B/loans/$ID")
[ "$D" = "204" ] || { echo "DELETE /loans/$ID répond $D : on attend 204."; exit 1; }
for M in GET PUT DELETE; do
  C=$(curl -s -o "$T/r.json" -w '%{http_code}' -X $M "$B/loans/$ID" -H "Content-Type: application/json" -d '{}')
  [ "$C" = "404" ] || { echo "$M /loans/$ID sur un emprunt supprimé répond $C : on attend 404."; exit 1; }
  grep -q 'Emprunt introuvable' "$T/r.json" || { echo "$M /loans/$ID répond 404 sans « Emprunt introuvable » : la route $M '/:id' existe-t-elle ?"; exit 1; }
done
echo "Les cinq routes répondent les bons codes : 201 avec Location, 200, 204, et 404 pour un emprunt inconnu."
```

````solution
`src/loans-router.js` :

```javascript
import { Router } from 'express';
import * as loans from './loans-repository.js';

export const loansRouter = Router();

loansRouter.get('/', async (req, res) => {
  res.json(await loans.findAll());
});

loansRouter.get('/:id', async (req, res) => {
  const loan = await loans.findById(Number(req.params.id));
  if (!loan) return res.status(404).json({ error: 'Emprunt introuvable' });
  res.json(loan);
});

loansRouter.post('/', async (req, res) => {
  const loan = await loans.create(req.body);
  res.status(201).location(`/loans/${loan.id}`).json(loan);
});

loansRouter.put('/:id', async (req, res) => {
  const loan = await loans.update(Number(req.params.id), req.body);
  if (!loan) return res.status(404).json({ error: 'Emprunt introuvable' });
  res.json(loan);
});

loansRouter.delete('/:id', async (req, res) => {
  const deleted = await loans.remove(Number(req.params.id));
  if (!deleted) return res.status(404).json({ error: 'Emprunt introuvable' });
  res.status(204).end();
});
```

`src/app.js` :

```javascript
import express from 'express';
import { loansRouter } from './loans-router.js';

export const app = express();

app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ status: 'ok' });
});

app.use('/loans', loansRouter);

app.use((req, res) => {
  res.status(404).json({ error: 'Route inconnue' });
});
```

Les fichiers complets, écrits par une commande :

```bash
cd ~/byte-layers/node/loans-express
mkdir -p src
cat > src/loans-router.js <<'EOF'
import { Router } from 'express';
import * as loans from './loans-repository.js';

export const loansRouter = Router();

loansRouter.get('/', async (req, res) => {
  res.json(await loans.findAll());
});

loansRouter.get('/:id', async (req, res) => {
  const loan = await loans.findById(Number(req.params.id));
  if (!loan) return res.status(404).json({ error: 'Emprunt introuvable' });
  res.json(loan);
});

loansRouter.post('/', async (req, res) => {
  const loan = await loans.create(req.body);
  res.status(201).location(`/loans/${loan.id}`).json(loan);
});

loansRouter.put('/:id', async (req, res) => {
  const loan = await loans.update(Number(req.params.id), req.body);
  if (!loan) return res.status(404).json({ error: 'Emprunt introuvable' });
  res.json(loan);
});

loansRouter.delete('/:id', async (req, res) => {
  const deleted = await loans.remove(Number(req.params.id));
  if (!deleted) return res.status(404).json({ error: 'Emprunt introuvable' });
  res.status(204).end();
});
EOF
cat > src/app.js <<'EOF'
import express from 'express';
import { loansRouter } from './loans-router.js';

export const app = express();

app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ status: 'ok' });
});

app.use('/loans', loansRouter);

app.use((req, res) => {
  res.status(404).json({ error: 'Route inconnue' });
});
EOF
```
````

## 03.2 - Tester les routes avec curl

Testez chaque route à la main, dans l'ordre d'une vie d'emprunt. D'abord une création ; `-i` affiche le statut et les en-têtes :

```bash
curl -i -X POST http://localhost:3050/loans -H "Content-Type: application/json" -d '{"title":"Dune","borrower":"Karim","dueDate":"2026-12-15","returned":false}'
```

La réponse est `HTTP/1.1 201 Created`, avec `Location: /loans/1` et l'emprunt, `{"id":1,…}`. Ouvrez `data/loans.json` dans l'éditeur : l'emprunt y est écrit. Marquez-le rendu, en envoyant l'emprunt complet :

```bash
curl -X PUT http://localhost:3050/loans/1 -H "Content-Type: application/json" -d '{"title":"Dune","borrower":"Karim","dueDate":"2026-12-15","returned":true}'
```

Supprimez-le ; `-i` montre que la réponse n'a pas de corps :

```bash
curl -i -X DELETE http://localhost:3050/loans/1
```

`204 No Content`, sans corps. Un `curl -i http://localhost:3050/loans/1` répond maintenant `404` avec `{"error":"Emprunt introuvable"}`. Si votre emprunt n'a pas reçu l'identifiant 1 (parce que vous en aviez déjà créé), adaptez le numéro.

🧪 **Expérience — un corps sans `Content-Type`.** Relancez la création sans l'option `-H` : `curl -X POST http://localhost:3050/loans -d '{"title":"Dune"}'`. L'API répond `201`, mais l'emprunt créé n'a qu'un `id` : `express.json()` n'a pas lu le corps, annoncé comme un formulaire, et `req.body` valait `undefined`. Rien ne refuse encore ce qui est faux : c'est l'objet de l'étape suivante. Supprimez cet emprunt vide avec un `DELETE`.

```acknowledge
J'ai créé, remplacé et supprimé un emprunt avec curl
```
