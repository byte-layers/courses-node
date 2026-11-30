---
title: "01 - Créer le projet et démarrer un premier serveur"
description: "Vérifier Node, créer le projet npm en modules ES, installer Express 5, puis écrire app.js (l'application) et server.js (la mise en écoute) : une route /health et une réponse 404 en JSON, lancées avec node --watch."
---

Cette étape pose le projet. La première section est un **support** : elle prépare le dossier et installe Express, chaque bloc se lance avec ▶. La seconde est un **objectif** : vous écrivez l'application.

## 01.1 - Créer le projet et installer Express

Le lab utilise des fonctions récentes de Node (`import.meta.dirname`, `--env-file-if-exists`, `node --test` qui trouve seul les fichiers de test). Il faut Node 22 ou plus ; le lab est testé avec Node 24. Affichez votre version :

```exec
node -v
```

La commande affiche `v24.18.0` ou une autre version ; si le premier nombre est plus petit que 22, installez Node 24 (LTS) depuis nodejs.org, ou avec nvm : `nvm install 24`.

Créez le dossier du projet, un `package.json`, et passez le projet en **modules ES** (`import` / `export`) :

```exec
mkdir -p ~/byte-layers/node/loans-express && cd ~/byte-layers/node/loans-express && npm init -y && npm pkg set type=module
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `mkdir -p ~/byte-layers/node/loans-express` | crée le dossier du lab, et ses parents s'il le faut, sans erreur s'il existe |
> | `&& cd …` | s'y place, si la commande précédente a réussi |
> | `npm init -y` | crée un `package.json` avec les valeurs par défaut |
> | `npm pkg set type=module` | ajoute `"type": "module"` au `package.json` : les fichiers `.js` du projet sont des modules ES |

Installez Express, la première dépendance du projet :

```exec
cd ~/byte-layers/node/loans-express && npm install express
```

npm installe **Express 5** (la version 5.3 au moment d'écrire), et l'inscrit dans `dependencies`. Express 5 transmet tout seul au gestionnaire d'erreurs une promesse rejetée dans une route `async` : avec Express 4, il fallait l'attraper soi-même.

Ouvrez `package.json` : il a `"type": "module"`, et ses `dependencies` citent `"express": "^5.3.0"` (ou plus récent).

```acknowledge
Le projet est créé, et Express 5 est installé
```

## 01.2 - Écrire l'application et la mettre en écoute

<!-- goal: implement, run -->

Le code se range dans deux fichiers. **`src/app.js`** construit l'application Express (ses middlewares, ses routes) et l'**exporte** sans la démarrer ; **`src/server.js`** l'importe et la met en écoute sur un port. Une application qui ne démarre pas toute seule peut être lancée ailleurs, par exemple sur un port libre dans un test.

Trois éléments forment la première version de l'application :

| Élément | Rôle |
|---|---|
| `app.use(express.json())` | un **middleware** qui lit le corps des requêtes `Content-Type: application/json` et le range dans `req.body` |
| `app.get('/health', …)` | une route de santé : répond `{ "status": "ok" }`, pour vérifier que l'API tourne |
| un dernier `app.use((req, res) => …)` | appelé seulement si aucune route n'a répondu : un `404` **en JSON**, au lieu de la page HTML par défaut d'Express |

🚧 **À écrire** : créez `src/app.js` avec le squelette suivant, et complétez les trois `TODO`.

```javascript
import express from 'express';

export const app = express();

// TODO : le middleware express.json(), avec app.use

// TODO : une route GET /health, qui répond en JSON l'objet { status: 'ok' }

// TODO : un middleware final (req, res), qui répond le statut 404
//        avec res.status(…).json({ error: 'Route inconnue' })
```

📖 [`express.json()`](https://expressjs.com/en/5x/api/express/#expressjson) · [Écrire une route : `app.get`](https://expressjs.com/en/5x/api/application/#appmethod) · [Répondre : `res.status` et `res.json`](https://expressjs.com/en/5x/api/response/#resstatus)

```hint
Le middleware final se pose **après** toutes les routes, sans chemin : `app.use((req, res) => { … })`. `res.status(404)` renvoie la réponse elle-même, on peut donc enchaîner `.json(…)`.
```

`src/server.js` n'a que trois idées : importer l'application, lire le port dans la variable d'environnement `PORT` (3050 par défaut), et appeler `app.listen`. Le bloc suivant l'écrit :

```exec
mkdir -p ~/byte-layers/node/loans-express/src && cat > ~/byte-layers/node/loans-express/src/server.js <<'EOF'
import { app } from './app.js';

const port = Number(process.env.PORT ?? 3050);

app.listen(port, () => {
  console.log(`API des emprunts sur http://localhost:${port}`);
});
EOF
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `mkdir -p …/src` | crée le dossier `src` s'il n'existe pas encore |
> | `cat > …/src/server.js` | écrit ce que `cat` reçoit dans le fichier, créé ou remplacé |
> | `<<'EOF'` … `EOF` | donne à `cat` tout le texte jusqu'à la ligne `EOF` ; les guillemets autour du premier `EOF` empêchent le shell de remplacer `${port}` |

Ajoutez un script `dev` au `package.json`. **`node --watch`** relance le serveur à chaque fichier enregistré : vous n'aurez plus à l'arrêter et le relancer.

```exec
cd ~/byte-layers/node/loans-express && npm pkg set scripts.dev="node --watch src/server.js"
```

Ouvrez un **second terminal** : le serveur va occuper celui où il tourne. Le bloc suivant reste occupé tant que l'API tourne : **copiez-le** dans ce terminal.

```bash
cd ~/byte-layers/node/loans-express && npm run dev
```

Le terminal affiche `API des emprunts sur http://localhost:3050`. Dans l'autre terminal, interrogez la route de santé, puis une route qui n'existe pas :

```bash
curl -i http://localhost:3050/health
```

La réponse commence par `HTTP/1.1 200 OK`, avec `Content-Type: application/json; charset=utf-8`, et finit par `{"status":"ok"}`. Essayez `curl http://localhost:3050/nimporte` : `{"error":"Route inconnue"}`.

Le contrôle suivant lance **sa propre copie** de votre API, sur le port 3059 et avec un fichier de données temporaire, le temps de ses requêtes, puis l'arrête : votre serveur du port 3050 peut continuer de tourner.

```verify
cd ~/byte-layers/node/loans-express 2>/dev/null || { echo "Le dossier ~/byte-layers/node/loans-express n'existe pas : reprenez l'étape 01."; exit 1; }
T=$(mktemp -d)
PORT=3059 LOANS_FILE="$T/loans.json" node src/server.js > "$T/log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null; rm -rf "$T"' EXIT
B=http://localhost:3059
for i in $(seq 1 25); do curl -s -o /dev/null "$B/health" && break; sleep 0.2; done
curl -s -o /dev/null "$B/health" || { echo "L'API ne démarre pas (le contrôle lance sa propre copie sur le port 3059) :"; tail -5 "$T/log"; exit 1; }
H=$(curl -s "$B/health")
echo "$H" | grep -q '"status":"ok"' || { echo "GET /health répond $H : on attend {\"status\":\"ok\"}."; exit 1; }
C=$(curl -s -o "$T/404.json" -w '%{http_code}' "$B/route-qui-n-existe-pas")
[ "$C" = "404" ] || { echo "Une route inconnue répond $C : on attend 404."; exit 1; }
grep -q '"error"' "$T/404.json" || { echo "La réponse 404 n'est pas du JSON avec une clé error : vérifiez le middleware final de app.js."; exit 1; }
echo "L'API répond sur /health, et en JSON 404 ailleurs."
```

````solution
`src/app.js` :

```javascript
import express from 'express';

export const app = express();

app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ status: 'ok' });
});

app.use((req, res) => {
  res.status(404).json({ error: 'Route inconnue' });
});
```

Le fichier complet, écrit par une commande :

```bash
cd ~/byte-layers/node/loans-express
mkdir -p src
cat > src/app.js <<'EOF'
import express from 'express';

export const app = express();

app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ status: 'ok' });
});

app.use((req, res) => {
  res.status(404).json({ error: 'Route inconnue' });
});
EOF
```
````
