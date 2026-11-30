---
title: "01 - Un premier serveur"
description: "Créer le projet, écrire un serveur node:http qui répond par une page HTML sur / et par 404 ailleurs, le lancer avec node --watch, puis lire la réponse entière avec curl -i."
---

Le premier serveur ne sait répondre qu'à une adresse, `/`, par une page HTML. Pour tout le reste, il répond **404**. C'est peu, mais tout y est déjà : une fonction appelée à chaque requête, un test de la méthode et du chemin, un statut, un en-tête `Content-Type` et un corps.

La section 01.1 est du **support** (créer le projet) ; en 01.2 vous écrivez le serveur et le lancez ; 01.3 observe sa réponse.

## 01.1 - Créer le projet

Le dossier du lab, un `package.json` (`npm init -y` l'écrit avec les valeurs par défaut, `npm pkg set type=module` y ajoute `"type": "module"`, pour écrire en modules ES), puis le squelette du serveur, `server.js`, avec ses `TODO` :

```exec
mkdir -p ~/byte-layers/node/http && cd ~/byte-layers/node/http && npm init -y > /dev/null && npm pkg set type=module && cat > server.js <<'EOF'
import { createServer } from "node:http";

const PORT = Number(process.env.PORT ?? 3043);

// TODO 1 : créer le serveur avec createServer ; la fonction reçoit (req, res)
//   - écrire dans le terminal la méthode et l'adresse de la requête
//   - GET / : statut 200, Content-Type text/html; charset=utf-8,
//     corps <!DOCTYPE html><title>Bibliothèque</title><h1>Bibliothèque</h1>
//   - sinon : statut 404, Content-Type text/plain; charset=utf-8, corps « Page introuvable »

// TODO 2 : mettre le serveur à l'écoute sur PORT, et l'écrire dans le terminal
EOF
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `mkdir -p ~/byte-layers/node/http && cd …` | crée le dossier du lab, sans erreur s'il existe déjà, et s'y place |
> | `npm init -y > /dev/null` | écrit un `package.json` sans poser de questions ; `> /dev/null` masque son affichage |
> | `npm pkg set type=module` | ajoute `"type": "module"` : `import` et `export` sont permis dans les fichiers `.js` |
> | `cat > server.js <<'EOF'` … `EOF` | écrit dans `server.js` les lignes comprises entre les deux marqueurs, telles quelles |

Aucun `npm install` : `node:http` est livré avec Node.js.

## 01.2 - Écrire le serveur et le lancer

<!-- goal: implement, run -->

Ouvrez `~/byte-layers/node/http/server.js` dans votre éditeur.

🚧 **À écrire** : remplacez les deux `TODO` de `server.js`. **`createServer`** reçoit une fonction `(req, res) => { … }`, que Node appelle à chaque requête. Dedans, `req.method` et `req.url` disent ce qui est demandé ; `res.writeHead(statut, { en-têtes })` puis `res.end(corps)` répondent. Gardez la réponse 404 en dernier : c'est elle qui répond quand rien d'autre n'a correspondu. Enfin, `server.listen(PORT, fonction)` ouvre le port et appelle la fonction une fois prêt.

📖 [http.createServer](https://nodejs.org/docs/latest-v24.x/api/http.html#httpcreateserveroptions-requestlistener) · [response.writeHead](https://nodejs.org/docs/latest-v24.x/api/http.html#responsewriteheadstatuscode-statusmessage-headers) · [server.listen](https://nodejs.org/docs/latest-v24.x/api/net.html#serverlisten).

```hint
Une seule condition suffit : `if (req.method === "GET" && req.url === "/") { … } else { … }`. Dans chaque branche, `res.writeHead(…)` puis `res.end(…)`. Le journal : `console.log(req.method, req.url)` en tête de la fonction.
```

Le bloc suivant lance le serveur. Il reste occupé tant que le serveur tourne : **copiez-le** dans un terminal à part plutôt que de le lancer avec ▶, qui envoie toutes les commandes dans un même terminal. **`node --watch`** relance le serveur chaque fois que vous enregistrez `server.js` : vous n'aurez plus à le redémarrer de tout le lab.

```bash
cd ~/byte-layers/node/http && node --watch server.js
```

Le terminal affiche `Serveur prêt : http://localhost:3043`. Le contrôle suivant demande `/` et une adresse inconnue. Il lance pour cela **sa propre copie** de votre `server.js`, sur le port 3049, le temps de ses requêtes, puis l'arrête : votre serveur du port 3043 peut continuer de tourner. C'est à cela que sert la ligne `const PORT = Number(process.env.PORT ?? 3043);` du squelette : le port vient de la variable d'environnement `PORT` quand elle existe, 3043 sinon.

```verify
cd ~/byte-layers/node/http 2>/dev/null || { echo "Le dossier ~/byte-layers/node/http n'existe pas : reprenez l'étape 01."; exit 1; }
LOG=$(mktemp)
PORT=3049 node server.js > "$LOG" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null' EXIT
B=http://localhost:3049
for i in $(seq 1 25); do curl -s -o /dev/null "$B/" && break; sleep 0.2; done
curl -s -o /dev/null "$B/" || { echo "server.js ne démarre pas (le contrôle le lance sur le port 3049) :"; tail -5 "$LOG"; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' "$B/")" = 200 ] || { echo "GET / doit répondre 200."; exit 1; }
curl -s -o /dev/null -w '%{content_type}' "$B/" | grep -q '^text/html' || { echo "GET / doit avoir l'en-tête Content-Type: text/html; charset=utf-8."; exit 1; }
curl -s "$B/" | grep -q '<h1>Bibliothèque</h1>' || { echo "La page d'accueil doit contenir <h1>Bibliothèque</h1>."; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' "$B/nulle-part")" = 404 ] || { echo "Une adresse inconnue doit répondre 404."; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' -X POST "$B/")" = 404 ] || { echo "POST / doit répondre 404 : la page d'accueil n'existe qu'en GET."; exit 1; }
echo "Le serveur répond : 200 sur /, 404 ailleurs."
```

````solution
`server.js` :

```javascript
import { createServer } from "node:http";

const PORT = Number(process.env.PORT ?? 3043);

const server = createServer((req, res) => {
  console.log(req.method, req.url);

  if (req.method === "GET" && req.url === "/") {
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
    res.end("<!DOCTYPE html><title>Bibliothèque</title><h1>Bibliothèque</h1>");
  } else {
    res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
    res.end("Page introuvable\n");
  }
});

server.listen(PORT, () => {
  console.log(`Serveur prêt : http://localhost:${PORT}`);
});
```

Le fichier complet, écrit par une commande :

```bash
cat > ~/byte-layers/node/http/server.js <<'EOF'
import { createServer } from "node:http";

const PORT = Number(process.env.PORT ?? 3043);

const server = createServer((req, res) => {
  console.log(req.method, req.url);

  if (req.method === "GET" && req.url === "/") {
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
    res.end("<!DOCTYPE html><title>Bibliothèque</title><h1>Bibliothèque</h1>");
  } else {
    res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
    res.end("Page introuvable\n");
  }
});

server.listen(PORT, () => {
  console.log(`Serveur prêt : http://localhost:${PORT}`);
});
EOF
```
````

## 01.3 - Lire la réponse du serveur

<!-- goal: observe -->

Ouvrez `http://localhost:3043` dans le navigateur : le titre « Bibliothèque » s'affiche. Regardez aussi le terminal du serveur : il a écrit `GET /`, puis souvent `GET /favicon.ico`, l'icône d'onglet que tout navigateur demande, et à laquelle votre serveur répond 404.

Observez maintenant la réponse entière : `curl -i` affiche la ligne de statut et les en-têtes avant le corps.

```bash
curl -i http://localhost:3043/nulle-part
```

La réponse commence par `HTTP/1.1 404 Not Found`, puis `Content-Type: text/plain; charset=utf-8` : ce sont vos deux arguments de `writeHead`. Les en-têtes `Date`, `Connection`, `Keep-Alive` et `Transfer-Encoding: chunked`, Node les a ajoutés seul. Le corps, `Page introuvable`, vient en dernier.

> 🧪 **Expérience** : supprimez `res.end(…)` dans la branche 404, enregistrez (le serveur redémarre), puis lancez `curl --max-time 3 http://localhost:3043/nulle-part`. Rien ne s'affiche, et curl s'arrête au bout de trois secondes sur `Operation timed out` : sans `res.end`, la réponse n'est jamais terminée, et le serveur ne signale rien. Remettez la ligne.

```acknowledge
J'ai lu la réponse entière avec curl -i
```
