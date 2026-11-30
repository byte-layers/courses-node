---
title: "01 - Le guichet : le projet, le compteur et le serveur"
description: "Support : créer le projet dans ~/byte-layers/node/realtime, recevoir en une commande le compteur qui avance toutes les trois secondes, le serveur HTTP qui sert les pages et compte les requêtes, et les quatre fichiers à écrire, encore vides. Lancer le serveur avec node --watch."
---

Cette étape est un **support** : chaque geste est une commande, que le bouton ▶ lance. Elle met en place ce qui n'est pas le sujet du lab (le compteur, le routage HTTP, les statistiques) pour que les étapes suivantes ne parlent que de temps réel.

## 01.1 - Créer le projet

Le dossier du lab, puis un `package.json` : `npm init -y` l'écrit avec les valeurs par défaut, et `npm pkg set type=module` y ajoute `"type": "module"`, pour écrire les fichiers en modules ES (`import`, `export`).

```exec
mkdir -p ~/byte-layers/node/realtime/public && cd ~/byte-layers/node/realtime && npm init -y && npm pkg set type=module
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `mkdir -p ~/byte-layers/node/realtime/public` | crée le dossier du lab et son sous-dossier `public`, qui recevra les pages ; `-p` crée aussi les dossiers parents, sans erreur s'ils existent |
> | `cd ~/byte-layers/node/realtime` | se place dans le dossier du lab |
> | `npm init -y` | écrit un `package.json` sans poser de questions |
> | `npm pkg set type=module` | ajoute le champ `"type": "module"` à ce `package.json` |
> | `&&` | enchaîne : la commande suivante ne part que si la précédente a réussi |

## 01.2 - Le compteur, le serveur et les quatre fichiers à écrire

Le bloc suivant écrit d'un coup ce qui n'est pas le sujet du lab : le compteur du guichet (`counter.js`), le serveur HTTP (`server.js`), et les quatre fichiers que vous écrirez, en version d'attente.

```exec
cd ~/byte-layers/node/realtime
cat > counter.js <<'EOF'
// Le guichet : le numéro appelé avance tout seul, toutes les 3 secondes.
const listeners = new Set();

export const counter = {
  number: 1,
  next() {
    this.number += 1;
    for (const listener of listeners) listener(this.number);
  },
  onChange(listener) {
    listeners.add(listener);
    return () => listeners.delete(listener);
  },
  get subscribers() {
    return listeners.size;
  },
};

setInterval(() => counter.next(), Number(process.env.TICK_MS ?? 3000));
EOF
cat > server.js <<'EOF'
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { counter } from './counter.js';
import { number } from './polling.js';
import { nextNumber } from './long-polling.js';
import { events } from './sse.js';
import { attachWebSocket } from './websocket.js';

const PORT = Number(process.env.PORT ?? 3060);
const stats = { polling: 0, 'long-polling': 0, sse: 0, websocket: 0 };

function json(res, data) {
  res.writeHead(200, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(data));
}

const server = createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host}`);
  if (url.pathname === '/number') {
    stats.polling += 1;
    return number(req, res);
  }
  if (url.pathname === '/number/next') {
    stats['long-polling'] += 1;
    return nextNumber(req, res, Number(url.searchParams.get('since')));
  }
  if (url.pathname === '/events') {
    stats.sse += 1;
    return events(req, res);
  }
  if (url.pathname === '/stats') return json(res, stats);
  if (url.pathname === '/subscribers') return json(res, { subscribers: counter.subscribers });
  try {
    const html = await readFile(new URL(`./public${url.pathname}`, import.meta.url));
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    res.end(html);
  } catch {
    res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Page introuvable');
  }
});

attachWebSocket(server, () => { stats.websocket += 1; });
server.listen(PORT, () => console.log(`Guichet sur http://localhost:${PORT}`));
EOF
cat > polling.js <<'EOF'
export function number(req, res) {
  res.writeHead(501, { 'Content-Type': 'text/plain; charset=utf-8' });
  res.end('À écrire');
}
EOF
cat > long-polling.js <<'EOF'
export function nextNumber(req, res, since) {
  res.writeHead(501, { 'Content-Type': 'text/plain; charset=utf-8' });
  res.end('À écrire');
}
EOF
cat > sse.js <<'EOF'
export function events(req, res) {
  res.writeHead(501, { 'Content-Type': 'text/plain; charset=utf-8' });
  res.end('À écrire');
}
EOF
cat > websocket.js <<'EOF'
export function attachWebSocket(server, onConnection) {
  // À écrire à l'étape 05
}
EOF
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cd ~/byte-layers/node/realtime` | se place dans le dossier du lab : les fichiers sont écrits là |
> | `cat > counter.js <<'EOF'` … `EOF` | écrit dans `counter.js`, créé ou remplacé, les lignes entre les deux marqueurs, telles quelles (un *here-document*) ; les guillemets autour du premier `EOF` empêchent le shell d'interpréter les `$` du texte |

Les six fichiers sont écrits par le même geste, six `cat > … <<'EOF'` l'un après l'autre.

Ouvrez les fichiers dans votre éditeur à mesure que vous lisez ce qui suit.

**Le compteur**, `counter.js`. Le numéro appelé avance tout seul toutes les trois secondes, et prévient les fonctions qui se sont abonnées. Vos fichiers se serviront de trois pièces :

| Pièce | Ce qu'elle fait |
|---|---|
| `counter.number` | le numéro appelé en ce moment |
| `counter.next()` | appelle le numéro suivant, et prévient tous les abonnés |
| `counter.onChange(fonction)` | abonne une fonction : elle recevra chaque nouveau numéro. Rend une autre fonction, qui **désabonne** quand on l'appelle |

`counter.subscribers` dit combien de fonctions sont abonnées : les vérifications s'en servent pour contrôler que vous vous désabonnez quand un client s'en va. La variable d'environnement `TICK_MS` change le rythme ; sans elle, c'est 3000 millisecondes. Les vérifications s'en servent pour accélérer le guichet.

**Le serveur**, `server.js`, écrit avec `node:http`, sans framework. Il sert les pages du dossier `public`, envoie chaque route temps réel au fichier qui la traite, et compte les requêtes reçues par mode :

| Adresse | Traitée par | Pour |
|---|---|---|
| `GET /number` | `number(req, res)`, dans `polling.js` | le polling (étape 02) |
| `GET /number/next?since=7` | `nextNumber(req, res, since)`, dans `long-polling.js` | le long polling (étape 03) |
| `GET /events` | `events(req, res)`, dans `sse.js` | les Server-Sent Events (étape 04) |
| `ws://localhost:3060` | `attachWebSocket(server, …)`, dans `websocket.js` | WebSocket (étape 05) |
| `GET /stats` | le serveur lui-même | le nombre de requêtes reçues par mode, depuis le démarrage |
| `GET /subscribers` | le serveur lui-même | le nombre d'abonnés du compteur en ce moment |
| `GET /polling.html`, … | le serveur lui-même | les pages du dossier `public` |

Pour WebSocket, le serveur ne compte pas des requêtes mais des **connexions** : il passe à `attachWebSocket` une fonction à appeler à chaque nouvelle connexion.

**Les quatre fichiers à écrire**. `server.js` importe `polling.js`, `long-polling.js`, `sse.js` et `websocket.js` : sans eux, il ne démarrerait pas. Ils existent donc en version d'attente, où chaque route répond `501 Not Implemented`, « pas encore écrit ». Voici `polling.js` :

```js
export function number(req, res) {
  res.writeHead(501, { 'Content-Type': 'text/plain; charset=utf-8' });
  res.end('À écrire');
}
```

Vous remplacerez un fichier à chaque étape, et vous écrirez aussi, à chaque étape, la page qui affiche le numéro.

## 01.3 - Lancer le serveur

Ouvrez un deuxième terminal, que ce lab appelle **Serveur**, et lancez-y le serveur. Il occupe ce terminal tant qu'il tourne : les autres commandes se tapent dans le premier.

```bash
cd ~/byte-layers/node/realtime && node --watch server.js
```

L'option **`--watch`** relance le serveur chaque fois que vous enregistrez un des fichiers qu'il importe : vous n'aurez pas à l'arrêter à chaque étape. Le terminal affiche :

```text
Guichet sur http://localhost:3060
```

Ouvrez http://localhost:3060/stats dans votre navigateur. Le serveur vient de démarrer, il n'a encore rien reçu :

```json
{"polling":0,"long-polling":0,"sse":0,"websocket":0}
```

Les compteurs repartent de zéro à chaque redémarrage, donc à chaque fichier enregistré. Dans le premier terminal, demandez le numéro appelé :

```bash
curl -i http://localhost:3060/number
```

La route existe, mais `polling.js` n'est encore qu'un fichier d'attente : `HTTP/1.1 501 Not Implemented`, puis `À écrire`. C'est l'objet de l'étape suivante.

```acknowledge
Le serveur tourne sur le port 3060
```
