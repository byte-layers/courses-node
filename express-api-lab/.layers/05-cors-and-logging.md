---
title: "05 - Ajouter CORS et un journal des requêtes"
description: "Deux besoins, deux dépendances : le paquet cors pour qu'un front servi sur un autre port puisse appeler l'API, réglé sur une seule origine, et morgan pour écrire une ligne par requête dans le terminal du serveur."
---

L'API marche avec curl. Un front servi par un autre serveur, par exemple sur `http://localhost:3053`, sera pourtant bloqué par son navigateur : c'est la règle de **même origine**, et l'API doit dire elle-même quelles origines elle accepte, par les en-têtes **CORS**. Et quand une requête échoue, le terminal du serveur ne montre rien : il manque un **journal**. Express ne fait ni l'un ni l'autre ; deux paquets le font, chacun en une ligne.

## 05.1 - Autoriser le front avec cors

<!-- goal: install, configure -->

Le bit [CORS : une page qui appelle une API d'une autre origine](https://byte-layers.com/fr/bits/cors) explique le mécanisme. Côté API, il se résume à deux choses : ajouter l'en-tête `Access-Control-Allow-Origin` aux réponses, et répondre à la requête `OPTIONS` (la **pré-vérification**) que le navigateur envoie avant un `PUT`, un `DELETE` ou un `POST` en JSON. Le paquet **cors** fournit un middleware qui fait les deux.

```exec
cd ~/byte-layers/node/loans-express && npm install cors
```

Appelé sans option, `cors()` répond `Access-Control-Allow-Origin: *` : n'importe quel site peut lire l'API depuis le navigateur de ses visiteurs. On règle plutôt la seule origine du front, avec l'option `origin`.

🚧 **À écrire** : dans `src/app.js`, branchez le middleware du paquet **cors** pour qu'il autorise la seule origine du front, `http://localhost:3053`, et pour toutes les routes : un middleware ne s'applique qu'aux routes déclarées après lui.

📖 [Le paquet cors : configurer une seule origine](https://github.com/expressjs/cors#configuring-cors) · [MDN : `Access-Control-Allow-Origin`](https://developer.mozilla.org/fr/docs/Web/HTTP/Reference/Headers/Access-Control-Allow-Origin)

```hint
La ligne, avant `express.json()` et les routes : `app.use(cors({ origin: 'http://localhost:3053' }));`, avec `import cors from 'cors';` en tête. L'origine s'écrit sans barre finale. Un navigateur compare l'origine caractère par caractère : `http://localhost:3053/` ne correspond pas.
```

Une requête qui annonce l'origine du front reçoit maintenant l'en-tête ; `-H "Origin: …"` imite ce qu'envoie le navigateur :

```bash
curl -i http://localhost:3050/loans -H "Origin: http://localhost:3053"
```

Simulez ensuite la pré-vérification d'un `PUT`, comme le ferait le navigateur :

```bash
curl -i -X OPTIONS http://localhost:3050/loans/1 -H "Origin: http://localhost:3053" -H "Access-Control-Request-Method: PUT" -H "Access-Control-Request-Headers: content-type"
```

La réponse est `204 No Content`, avec `Access-Control-Allow-Origin: http://localhost:3053`, `Access-Control-Allow-Methods: GET,HEAD,PUT,PATCH,POST,DELETE` et `Access-Control-Allow-Headers: content-type`. Refaites la première requête avec `-H "Origin: http://localhost:4000"` : l'en-tête `Access-Control-Allow-Origin` n'y est pas, et un navigateur sur ce port bloquerait la réponse.

```verify
cd ~/byte-layers/node/loans-express 2>/dev/null || { echo "Le dossier ~/byte-layers/node/loans-express n'existe pas : reprenez l'étape 01."; exit 1; }
T=$(mktemp -d)
PORT=3059 LOANS_FILE="$T/loans.json" node src/server.js > "$T/log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null; rm -rf "$T"' EXIT
B=http://localhost:3059
for i in $(seq 1 25); do curl -s -o /dev/null "$B/health" && break; sleep 0.2; done
curl -s -o /dev/null "$B/health" || { echo "L'API ne démarre pas (le contrôle lance sa propre copie sur le port 3059) :"; tail -5 "$T/log"; exit 1; }
[ -d node_modules/cors ] || { echo "Le paquet cors n'est pas installé : npm install cors."; exit 1; }
A=$(curl -s -D - -o /dev/null "$B/loans" -H "Origin: http://localhost:3053" | tr -d '\r' | grep -i '^access-control-allow-origin:' | cut -d' ' -f2)
[ "$A" = "http://localhost:3053" ] || { echo "Une requête de l'origine http://localhost:3053 reçoit Access-Control-Allow-Origin « $A » : on attend exactement http://localhost:3053. cors({ origin: … }) est-il branché avant les routes ?"; exit 1; }
O=$(curl -s -D - -o /dev/null "$B/loans" -H "Origin: http://localhost:4000" | tr -d '\r' | grep -i '^access-control-allow-origin:' | cut -d' ' -f2)
[ -z "$O" ] || [ "$O" = "http://localhost:3053" ] || { echo "L'origine http://localhost:4000 est autorisée ($O) : réglez origin sur la seule origine du front, pas sur *."; exit 1; }
P=$(curl -s -D - -o /dev/null -X OPTIONS "$B/loans/1" -H "Origin: http://localhost:3053" -H "Access-Control-Request-Method: PUT" -H "Access-Control-Request-Headers: content-type" | tr -d '\r')
echo "$P" | head -1 | grep -q ' 204' || { echo "La pré-vérification OPTIONS répond « $(echo "$P" | head -1) » : on attend 204."; exit 1; }
echo "$P" | grep -i '^access-control-allow-methods:' | grep -q PUT || { echo "La pré-vérification n'autorise pas PUT."; exit 1; }
echo "L'API autorise le front de http://localhost:3053, et lui seul, y compris la pré-vérification."
```

````solution
`src/app.js` :

```javascript
import express from 'express';
import cors from 'cors';
import { loansRouter } from './loans-router.js';

export const app = express();

app.use(cors({ origin: 'http://localhost:3053' }));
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
import cors from 'cors';
import { loansRouter } from './loans-router.js';

export const app = express();

app.use(cors({ origin: 'http://localhost:3053' }));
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

## 05.2 - Un journal des requêtes avec morgan

<!-- goal: install, configure -->

Le paquet **morgan** est un middleware qui écrit une ligne par requête dans le terminal du serveur, une fois la réponse partie : la méthode, le chemin, le statut, la durée. Il a des **formats** tout faits ; `dev` est coloré et court, pensé pour le développement, et `combined` suit le format des journaux d'Apache, pensé pour la production.

```exec
cd ~/byte-layers/node/loans-express && npm install morgan
```

🚧 **À écrire** : dans `src/app.js`, branchez morgan avec le format de développement, de sorte que **toutes** les requêtes soient journalisées, même celles qu'un middleware suivant refuserait.

📖 [morgan : les formats prédéfinis](https://github.com/expressjs/morgan#predefined-formats)

```hint
En premier middleware, avant `cors` : `app.use(morgan('dev'));`, avec `import morgan from 'morgan';` en tête.
```

Lancez quelques requêtes, dont une fausse, et regardez le terminal du serveur :

```bash
curl -s http://localhost:3050/loans > /dev/null; curl -s http://localhost:3050/loans/999 > /dev/null; curl -s -X POST http://localhost:3050/loans -H "Content-Type: application/json" -d '{}' > /dev/null
```

Le terminal du serveur affiche une ligne par requête, le statut en couleur :

```text
GET /loans 200 2.104 ms - 2
GET /loans/999 404 1.012 ms - 31
POST /loans 400 7.436 ms - 230
```

Le dernier nombre est la taille du corps de la réponse, en octets ; les durées et les tailles varient chez vous.

```verify
cd ~/byte-layers/node/loans-express 2>/dev/null || { echo "Le dossier ~/byte-layers/node/loans-express n'existe pas : reprenez l'étape 01."; exit 1; }
T=$(mktemp -d)
PORT=3059 LOANS_FILE="$T/loans.json" node src/server.js > "$T/log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null; rm -rf "$T"' EXIT
B=http://localhost:3059
for i in $(seq 1 25); do curl -s -o /dev/null "$B/health" && break; sleep 0.2; done
curl -s -o /dev/null "$B/health" || { echo "L'API ne démarre pas (le contrôle lance sa propre copie sur le port 3059) :"; tail -5 "$T/log"; exit 1; }
grep -q "morgan(" src/app.js || { echo "src/app.js n'appelle pas morgan(…) : branchez app.use(morgan('dev'))."; exit 1; }
curl -s -o /dev/null "$B/loans/999"
sleep 0.5
grep -q 'GET /loans/999 .*404' "$T/log" || { echo "La copie de l'API lancée par ce contrôle, sur le port 3059, n'a pas écrit « GET /loans/999 404 » dans son terminal. Son journal :"; cat "$T/log"; exit 1; }
echo "Chaque requête laisse une ligne dans le terminal du serveur."
```

````solution
`src/app.js` :

```javascript
import express from 'express';
import cors from 'cors';
import morgan from 'morgan';
import { loansRouter } from './loans-router.js';

export const app = express();

app.use(morgan('dev'));
app.use(cors({ origin: 'http://localhost:3053' }));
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
import cors from 'cors';
import morgan from 'morgan';
import { loansRouter } from './loans-router.js';

export const app = express();

app.use(morgan('dev'));
app.use(cors({ origin: 'http://localhost:3053' }));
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
