---
title: "04 - Valider les corps avec zod, et répondre les erreurs en JSON"
description: "Ajouter la bibliothèque zod pour décrire un emprunt valide, écrire un middleware de validation qui répond 400 avec la liste des champs fautifs, le brancher sur POST et PUT, puis ajouter le middleware d'erreurs d'Express pour un JSON mal formé ou une panne."
---

L'API accepte aujourd'hui n'importe quoi : un emprunt sans titre, une date « demain », un corps vide. Il faut un contrôle à l'entrée, et Express n'en fournit pas. Vous ajoutez la deuxième dépendance du projet, **zod**, une bibliothèque qui décrit la forme attendue d'une donnée (un **schéma**) et dit précisément ce qui ne va pas. Le serveur tourne toujours dans son terminal.

## 04.1 - Décrire un emprunt valide avec zod

<!-- goal: install, implement -->

Installez zod :

```exec
cd ~/byte-layers/node/loans-express && npm install zod
```

Un schéma zod se construit en enchaînant des fonctions : `z.string()` attend une chaîne, `.trim()` retire les espaces autour, `.min(1, message)` exige au moins un caractère, et le message s'affichera tel quel dans la réponse. `schema.safeParse(valeur)` rend `{ success: true, data }`, ou `{ success: false, error }`, où `error.issues` liste chaque problème avec son chemin (`path`) et son message.

| Champ | Règle | Fonction zod |
|---|---|---|
| `title` | une chaîne non vide, espaces retirés | `z.string(…).trim().min(1, …)` |
| `borrower` | une chaîne non vide, espaces retirés | la même chose |
| `dueDate` | une date au format `AAAA-MM-JJ` | `z.iso.date(…)` |
| `returned` | un booléen, `false` s'il est absent | `z.boolean(…).default(false)` |

`{ error: '…' }` passé à `z.string(…)` donne le message quand le champ manque ou n'a pas le bon type ; sans lui, zod répond en anglais (`Invalid input: expected string, received undefined`).

🚧 **À écrire** : créez `src/loan-schema.js` avec le squelette suivant, et complétez les `TODO`. Le schéma reprend le tableau ; `validate(schema)` est une fonction qui **fabrique un middleware** : on l'appellera dans les routes, `validate(loanSchema)`.

```javascript
import { z } from 'zod';

export const loanSchema = z.object({
  title: z.string({ error: 'le titre est obligatoire' }).trim().min(1, 'le titre est obligatoire'),
  // TODO : borrower, sur le même modèle, message « l'emprunteur est obligatoire »
  // TODO : dueDate avec z.iso.date, message « la date doit être au format AAAA-MM-JJ »
  // TODO : returned avec z.boolean, message « returned doit valoir true ou false »,
  //        et .default(false)
});

export function validate(schema) {
  return (req, res, next) => {
    // TODO : valider req.body avec schema.safeParse
    // TODO : en cas d'échec, répondre 400 avec
    //        { error: 'Données invalides', issues } où issues associe à chaque
    //        élément de result.error.issues { field: path.join('.'), message }
    // TODO : sinon, remplacer req.body par result.data, puis appeler next()
  };
}
```

Remplacer `req.body` par `result.data` n'est pas un détail : ce sont les données **nettoyées** par le schéma (espaces retirés, `returned` complété), et seulement les champs qu'il connaît. Un champ inattendu, comme `"admin": true`, n'arrive pas jusqu'au repository.

Dans `src/loans-router.js`, importez `loanSchema` et `validate`, et ajoutez `validate(loanSchema)` comme **second argument** des routes `POST` et `PUT`, entre le chemin et la fonction : Express appelle les middlewares d'une route dans l'ordre, et la fonction n'est appelée que si `validate` a appelé `next()`.

📖 [zod : définir un schéma d'objet](https://zod.dev/api#objects) · [zod : `z.iso.date`](https://zod.dev/api#iso-dates) · [zod : `safeParse` et les erreurs](https://zod.dev/basics#handling-errors) · [Express : plusieurs fonctions de rappel sur une route](https://expressjs.com/en/guide/routing/#route-handlers)

```hint
La boucle sur les erreurs : `result.error.issues.map((issue) => ({ field: issue.path.join('.'), message: issue.message }))`. Dans le routeur : `loansRouter.post('/', validate(loanSchema), async (req, res) => { … })`.
```

Envoyez un emprunt faux sur tous les champs :

```bash
curl -X POST http://localhost:3050/loans -H "Content-Type: application/json" -d '{"title":"  ","dueDate":"15/12/2026","returned":"oui"}'
```

L'API répond `400`, avec un message par champ :

```text
{"error":"Données invalides","issues":[{"field":"title","message":"le titre est obligatoire"},{"field":"borrower","message":"l'emprunteur est obligatoire"},{"field":"dueDate","message":"la date doit être au format AAAA-MM-JJ"},{"field":"returned","message":"returned doit valoir true ou false"}]}
```

```verify
cd ~/byte-layers/node/loans-express 2>/dev/null || { echo "Le dossier ~/byte-layers/node/loans-express n'existe pas : reprenez l'étape 01."; exit 1; }
T=$(mktemp -d)
PORT=3059 LOANS_FILE="$T/loans.json" node src/server.js > "$T/log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null; rm -rf "$T"' EXIT
B=http://localhost:3059
for i in $(seq 1 25); do curl -s -o /dev/null "$B/health" && break; sleep 0.2; done
curl -s -o /dev/null "$B/health" || { echo "L'API ne démarre pas (le contrôle lance sa propre copie sur le port 3059) :"; tail -5 "$T/log"; exit 1; }
grep -q '"zod"' package.json || { echo "zod n'est pas dans le package.json : lancez npm install zod."; exit 1; }
C=$(curl -s -o "$T/bad.json" -w '%{http_code}' -X POST "$B/loans" -H "Content-Type: application/json" -d '{"title":"  ","dueDate":"demain"}')
[ "$C" = "400" ] || { echo "Un emprunt sans titre ni emprunteur répond $C : on attend 400. validate(loanSchema) est-il branché sur POST ?"; exit 1; }
node -e '
const b = JSON.parse(require("fs").readFileSync(process.argv[1], "utf8"));
const f = (b.issues ?? []).map((i) => i.field);
for (const k of ["title", "borrower", "dueDate"]) if (!f.includes(k)) { console.log(`La réponse 400 ne signale pas le champ ${k} dans issues : ${JSON.stringify(b)}`); process.exit(1); }
' "$T/bad.json" || exit 1
C=$(curl -s -o "$T/ok.json" -w '%{http_code}' -X POST "$B/loans" -H "Content-Type: application/json" -d '{"title":" Contrôle ","borrower":"verify","dueDate":"2026-12-31","admin":true}')
[ "$C" = "201" ] || { echo "Un emprunt valide, sans returned, répond $C : on attend 201."; exit 1; }
node -e '
const l = JSON.parse(require("fs").readFileSync(process.argv[1], "utf8"));
if (l.returned !== false) { console.log("returned devrait valoir false par défaut : .default(false), et req.body = result.data."); process.exit(1); }
if (l.title !== "Contrôle") { console.log("Le titre n a pas été nettoyé de ses espaces : req.body = result.data ?"); process.exit(1); }
if ("admin" in l) { console.log("Le champ inconnu admin a été enregistré : remplacez req.body par result.data."); process.exit(1); }
' "$T/ok.json" || exit 1
ID=$(node -p 'JSON.parse(require("fs").readFileSync(process.argv[1],"utf8")).id' "$T/ok.json")
C=$(curl -s -o /dev/null -w '%{http_code}' -X PUT "$B/loans/$ID" -H "Content-Type: application/json" -d '{"title":"Contrôle"}')
[ "$C" = "400" ] || { echo "Un PUT incomplet répond $C : on attend 400. validate(loanSchema) est-il branché sur PUT ?"; exit 1; }
echo "Les emprunts invalides sont refusés en 400, champ par champ ; les valides sont nettoyés."
```

````solution
`src/loan-schema.js` :

```javascript
import { z } from 'zod';

export const loanSchema = z.object({
  title: z.string({ error: 'le titre est obligatoire' }).trim().min(1, 'le titre est obligatoire'),
  borrower: z.string({ error: "l'emprunteur est obligatoire" }).trim().min(1, "l'emprunteur est obligatoire"),
  dueDate: z.iso.date({ error: 'la date doit être au format AAAA-MM-JJ' }),
  returned: z.boolean({ error: 'returned doit valoir true ou false' }).default(false),
});

export function validate(schema) {
  return (req, res, next) => {
    const result = schema.safeParse(req.body);
    if (!result.success) {
      const issues = result.error.issues.map((issue) => ({
        field: issue.path.join('.'),
        message: issue.message,
      }));
      return res.status(400).json({ error: 'Données invalides', issues });
    }
    req.body = result.data;
    next();
  };
}
```

`src/loans-router.js` :

```javascript
import { Router } from 'express';
import * as loans from './loans-repository.js';
import { loanSchema, validate } from './loan-schema.js';

export const loansRouter = Router();

loansRouter.get('/', async (req, res) => {
  res.json(await loans.findAll());
});

loansRouter.get('/:id', async (req, res) => {
  const loan = await loans.findById(Number(req.params.id));
  if (!loan) return res.status(404).json({ error: 'Emprunt introuvable' });
  res.json(loan);
});

loansRouter.post('/', validate(loanSchema), async (req, res) => {
  const loan = await loans.create(req.body);
  res.status(201).location(`/loans/${loan.id}`).json(loan);
});

loansRouter.put('/:id', validate(loanSchema), async (req, res) => {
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

Les fichiers complets, écrits par une commande :

```bash
cd ~/byte-layers/node/loans-express
mkdir -p src
cat > src/loan-schema.js <<'EOF'
import { z } from 'zod';

export const loanSchema = z.object({
  title: z.string({ error: 'le titre est obligatoire' }).trim().min(1, 'le titre est obligatoire'),
  borrower: z.string({ error: "l'emprunteur est obligatoire" }).trim().min(1, "l'emprunteur est obligatoire"),
  dueDate: z.iso.date({ error: 'la date doit être au format AAAA-MM-JJ' }),
  returned: z.boolean({ error: 'returned doit valoir true ou false' }).default(false),
});

export function validate(schema) {
  return (req, res, next) => {
    const result = schema.safeParse(req.body);
    if (!result.success) {
      const issues = result.error.issues.map((issue) => ({
        field: issue.path.join('.'),
        message: issue.message,
      }));
      return res.status(400).json({ error: 'Données invalides', issues });
    }
    req.body = result.data;
    next();
  };
}
EOF
cat > src/loans-router.js <<'EOF'
import { Router } from 'express';
import * as loans from './loans-repository.js';
import { loanSchema, validate } from './loan-schema.js';

export const loansRouter = Router();

loansRouter.get('/', async (req, res) => {
  res.json(await loans.findAll());
});

loansRouter.get('/:id', async (req, res) => {
  const loan = await loans.findById(Number(req.params.id));
  if (!loan) return res.status(404).json({ error: 'Emprunt introuvable' });
  res.json(loan);
});

loansRouter.post('/', validate(loanSchema), async (req, res) => {
  const loan = await loans.create(req.body);
  res.status(201).location(`/loans/${loan.id}`).json(loan);
});

loansRouter.put('/:id', validate(loanSchema), async (req, res) => {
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
```
````

## 04.2 - Répondre les erreurs en JSON

<!-- goal: implement -->

Envoyez maintenant un JSON mal formé, où il manque une valeur :

```bash
curl -i -X POST http://localhost:3050/loans -H "Content-Type: application/json" -d '{"title":}'
```

La réponse est une **page HTML** d'erreur, avec la trace de la pile : `express.json()` n'a pas pu lire le corps, et a passé l'erreur au **gestionnaire d'erreurs** par défaut d'Express. Une API répond du JSON, même pour ses erreurs, et ne montre pas sa pile au client.

Un gestionnaire d'erreurs est un middleware à **quatre** paramètres, `(err, req, res, next)` : c'est le nombre de paramètres qui le distingue des autres, et il se place en dernier. Express 5 lui envoie aussi les promesses rejetées des routes `async`, par exemple un fichier de données illisible. Les erreurs d'Express et de `express.json()` portent leur code dans `err.status` (400 ici) ; une erreur sans `status` est une panne, un 500.

🚧 **À écrire** : à la fin de `src/app.js`, après le middleware du 404, ajoutez un gestionnaire d'erreurs qui :

- prend le statut dans `err.status`, ou 500 s'il est absent ;
- écrit l'erreur dans le terminal avec `console.error` seulement pour un 500 ;
- répond ce statut avec `{ error: … }` : le message de l'erreur (`err.message`) pour un 4xx, `'Erreur interne'` pour un 500, pour ne pas montrer de détail interne.

Gardez le quatrième paramètre, même inutilisé : nommez-le `_next`.

📖 [Écrire un gestionnaire d'erreurs Express](https://expressjs.com/en/guide/error-handling/#writing-error-handlers) · [Les erreurs des routes `async` avec Express 5](https://expressjs.com/en/guide/error-handling/#catching-errors)

```hint
`app.use((err, req, res, _next) => { const status = err.status ?? 500; … })`. Le test `status >= 500` décide à la fois du `console.error` et du message envoyé.
```

Relancez le JSON mal formé : `400`, et un corps JSON qui dit où la lecture a échoué, `{"error":"Unexpected token '}', \"{\"title\":}\" is not valid JSON"}`.

```verify
cd ~/byte-layers/node/loans-express 2>/dev/null || { echo "Le dossier ~/byte-layers/node/loans-express n'existe pas : reprenez l'étape 01."; exit 1; }
T=$(mktemp -d)
PORT=3059 LOANS_FILE="$T/loans.json" node src/server.js > "$T/log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null; rm -rf "$T"' EXIT
B=http://localhost:3059
for i in $(seq 1 25); do curl -s -o /dev/null "$B/health" && break; sleep 0.2; done
curl -s -o /dev/null "$B/health" || { echo "L'API ne démarre pas (le contrôle lance sa propre copie sur le port 3059) :"; tail -5 "$T/log"; exit 1; }
H=$(curl -s -D - -o "$T/malformed.txt" -X POST "$B/loans" -H "Content-Type: application/json" -d '{"title":}' | tr -d '\r')
echo "$H" | head -1 | grep -q ' 400' || { echo "Un JSON mal formé répond « $(echo "$H" | head -1) » : on attend 400."; exit 1; }
echo "$H" | grep -qi '^content-type: application/json' || { echo "Un JSON mal formé reçoit encore une page HTML : ajoutez le gestionnaire d'erreurs à quatre paramètres, en dernier dans app.js."; exit 1; }
grep -q '"error"' "$T/malformed.txt" || { echo "La réponse d'erreur n'a pas de clé error."; exit 1; }
grep -q 'node_modules' "$T/malformed.txt" && { echo "La réponse contient la pile d'appels : ne renvoyez que le message."; exit 1; }
echo "Les erreurs répondent en JSON, avec le bon statut."
```

````solution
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

app.use((err, req, res, _next) => {
  const status = err.status ?? 500;
  if (status >= 500) console.error(err);
  res.status(status).json({ error: status >= 500 ? 'Erreur interne' : err.message });
});
```

Le fichier complet, écrit par une commande :

```bash
cd ~/byte-layers/node/loans-express
mkdir -p src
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

app.use((err, req, res, _next) => {
  const status = err.status ?? 500;
  if (status >= 500) console.error(err);
  res.status(status).json({ error: status >= 500 ? 'Erreur interne' : err.message });
});
EOF
```
````
