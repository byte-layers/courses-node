---
title: "02 - Brancher Socket.io côté serveur et côté page"
description: "Attacher un serveur Socket.io au serveur HTTP, écouter les connexions et lire le nom envoyé par la page ; puis, dans la page, se connecter avec io() et afficher l'état de la connexion."
---

Socket.io a deux moitiés qui se parlent : un **serveur**, attaché au serveur HTTP de Node, et un **client**, dans la page. Le client ouvre la connexion ; le serveur reçoit un événement `connection` et un objet **`socket`** qui représente ce client, pour lui parler et l'écouter. Cette étape branche les deux moitiés, sans encore échanger de message.

## 02.1 - Le serveur Socket.io, attaché au serveur HTTP

<!-- goal: implement, connect -->

Côté serveur, tout part de la classe **`Server`** du paquet `socket.io`. On lui donne le serveur HTTP : elle s'y branche, sert le client à l'adresse `/socket.io/socket.io.js`, et accepte les connexions sur le même port. Les pièces de cette section :

| Pièce | Rôle |
|---|---|
| `new Server(server)` | crée le serveur Socket.io, branché sur le serveur HTTP `server` |
| `io.on('connection', (socket) => { … })` | appelle la fonction à chaque nouveau client, avec son `socket` |
| `socket.handshake.auth` | les données que le client a envoyées en se connectant ; ici, son nom |
| `socket.data` | un objet libre, pour ranger ce qu'on sait de ce client pendant la connexion |
| `socket.on('disconnect', (reason) => { … })` | appelle la fonction quand ce client s'en va, avec la raison |

🚧 **À écrire** : remplacez le contenu de `server.js` par le squelette suivant, et complétez les `TODO`.

```js
import { createServer } from 'node:http';
import express from 'express';
// TODO : importer la classe Server du paquet socket.io

const PORT = Number(process.env.PORT ?? 3061);
const app = express();
const server = createServer(app);
// TODO : const io, un new Server(…) branché sur server

app.use(express.static(`${import.meta.dirname}/public`));

// TODO : io.on('connection', …) : pour chaque socket,
//        ranger dans socket.data.name le nom reçu dans
//        socket.handshake.auth.name ('anonyme' par défaut),
//        puis console.log(`${socket.data.name} connecté`)
// TODO : dans le même gestionnaire, socket.on('disconnect', …) :
//        console.log du nom et de la raison reçue

server.listen(PORT, () => console.log(`Chat sur http://localhost:${PORT}`));
```

📖 [Le serveur Socket.io avec Express (tutoriel, étape 3)](https://socket.io/docs/v4/tutorial/step-3) · [`socket.handshake`](https://socket.io/docs/v4/server-socket-instance/#sockethandshake) · [`socket.data`](https://socket.io/docs/v4/server-socket-instance/#socketdata) · [l'événement `disconnect`](https://socket.io/docs/v4/server-socket-instance/#disconnect).

```hint
`import { Server } from 'socket.io';`, puis `const io = new Server(server);`. Dans `io.on('connection', (socket) => { … })`, `socket.data.name = socket.handshake.auth.name || 'anonyme';`.
```

Enregistrez : le serveur redémarre. Le contrôle suivant démarre votre serveur sur le port 3068, vérifie qu'il fournit le client Socket.io, puis s'y connecte avec ce client sous le nom `Verif`, et attend la ligne `Verif connecté` dans le terminal du serveur :

```verify
D=~/byte-layers/node/chat
cd "$D" 2>/dev/null || { echo "Le dossier $D n'existe pas : reprenez l'étape 01."; exit 1; }
LOG=$(mktemp)
PORT=3068 node server.js > "$LOG" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null' EXIT
for i in $(seq 1 25); do curl -s -o /dev/null http://localhost:3068/ && break; sleep 0.2; done
curl -s -o /dev/null http://localhost:3068/ || { echo "Votre serveur ne démarre pas :"; tail -5 "$LOG"; exit 1; }
CODE=$(curl -s -o /dev/null -w '%{http_code}' http://localhost:3068/socket.io/socket.io.js)
[ "$CODE" = 200 ] || { echo "/socket.io/socket.io.js répond $CODE : le serveur Socket.io n'est pas branché sur server (new Server(server))."; exit 1; }
node --input-type=module -e '
const code = (await import("node:fs")).readFileSync("node_modules/socket.io/client-dist/socket.io.esm.min.js", "utf8");
const { io } = await import("data:text/javascript," + encodeURIComponent(code));
const socket = io("http://localhost:3068", { auth: { name: "Verif" }, transports: ["websocket"], reconnection: false });
setTimeout(() => { console.log("Pas de connexion en 3 s : io.on(\"connection\", …) est-il écrit ?"); process.exit(1); }, 3000);
socket.on("connect_error", (e) => { console.log("Connexion refusée : " + e.message); process.exit(1); });
socket.on("connect", () => setTimeout(() => { socket.close(); setTimeout(() => process.exit(0), 300); }, 300));
' || exit 1
grep -q 'Verif connecté' "$LOG" || { echo "Le client s'est connecté, mais le serveur n'a pas écrit « Verif connecté » : rangez socket.handshake.auth.name dans socket.data.name et affichez-le."; exit 1; }
grep -q 'Verif.*déconnecté\|Verif.*disconnect' "$LOG" || { echo "À la déconnexion, le serveur n'a rien écrit : socket.on('disconnect', …) avec le nom et la raison."; exit 1; }
echo "Le serveur fournit le client Socket.io, reconnaît Verif à la connexion et voit son départ."
```

````solution
`server.js` :

```js
import { createServer } from 'node:http';
import express from 'express';
import { Server } from 'socket.io';

const PORT = Number(process.env.PORT ?? 3061);
const app = express();
const server = createServer(app);
const io = new Server(server);

app.use(express.static(`${import.meta.dirname}/public`));

io.on('connection', (socket) => {
  socket.data.name = socket.handshake.auth.name || 'anonyme';
  console.log(`${socket.data.name} connecté`);
  socket.on('disconnect', (reason) => {
    console.log(`${socket.data.name} déconnecté : ${reason}`);
  });
});

server.listen(PORT, () => console.log(`Chat sur http://localhost:${PORT}`));
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/node/chat/server.js <<'EOF'
import { createServer } from 'node:http';
import express from 'express';
import { Server } from 'socket.io';

const PORT = Number(process.env.PORT ?? 3061);
const app = express();
const server = createServer(app);
const io = new Server(server);

app.use(express.static(`${import.meta.dirname}/public`));

io.on('connection', (socket) => {
  socket.data.name = socket.handshake.auth.name || 'anonyme';
  console.log(`${socket.data.name} connecté`);
  socket.on('disconnect', (reason) => {
    console.log(`${socket.data.name} déconnecté : ${reason}`);
  });
});

server.listen(PORT, () => console.log(`Chat sur http://localhost:${PORT}`));
EOF
```
````

## 02.2 - Se connecter depuis la page

<!-- goal: implement, connect, run -->

Côté page, le script `/socket.io/socket.io.js` définit une fonction globale, **`io`**. Appelée sans adresse, `io()` se connecte au serveur qui a servi la page. Ses options acceptent **`auth`**, un objet envoyé au serveur avec la connexion : c'est lui que le serveur lit dans `socket.handshake.auth`. Le `socket` rendu émet deux événements utiles ici : **`connect`** quand la connexion est ouverte, **`disconnect`** quand elle tombe.

🚧 **À écrire** : ajoutez à la fin de `public/chat.js` le code suivant, et complétez les `TODO`.

```js
// TODO : const socket, la connexion ouverte par io(…),
//        avec l'option auth qui contient { name }

// TODO : socket.on('connect', …) : écrire « connecté » dans
//        status.textContent, et la classe 'on' dans status.className

// TODO : socket.on('disconnect', …) : écrire
//        « déconnecté, reconnexion… » et vider status.className
```

📖 [Le client Socket.io dans la page (tutoriel, étape 3)](https://socket.io/docs/v4/tutorial/step-3) · [l'option `auth` du client](https://socket.io/docs/v4/client-options/#auth) · [les événements `connect` et `disconnect`](https://socket.io/docs/v4/client-socket-instance/#events).

```hint
`const socket = io({ auth: { name } });` : `{ name }` est la forme courte de `{ name: name }`, la constante lue en tête du fichier.
```

Le contrôle suivant relit `public/chat.js` : la connexion avec `auth`, et les deux gestionnaires d'état.

```verify
F=~/byte-layers/node/chat/public/chat.js
[ -f "$F" ] || { echo "Il n'y a pas de $F : reprenez l'étape 01."; exit 1; }
node --check "$F" 2>/dev/null || { echo "chat.js contient une erreur de syntaxe :"; node --check "$F" 2>&1 | grep -m1 Error; exit 1; }
grep -Eq '(^|[^.[:alnum:]_])io\(' "$F" || { echo "chat.js n'ouvre pas la connexion : const socket = io(…)."; exit 1; }
grep -Eq '(^|[^[:alnum:]_])auth([^[:alnum:]_]|$)' "$F" || { echo "chat.js ouvre la connexion sans l'option auth : io({ auth: { name } })."; exit 1; }
grep -Eq "socket\.on\(\s*['\"]connect['\"]" "$F" || { echo "chat.js n'écoute pas l'événement connect : socket.on('connect', …)."; exit 1; }
grep -Eq "socket\.on\(\s*['\"]disconnect['\"]" "$F" || { echo "chat.js n'écoute pas l'événement disconnect : socket.on('disconnect', …)."; exit 1; }
grep -Eq "textContent\s*=.*['\"\`]connecté" "$F" || { echo "Le gestionnaire de connect n'écrit pas « connecté » dans l'état : status.textContent = 'connecté'."; exit 1; }
echo "La page se connecte avec son nom et affiche l'état de la connexion."
```

````solution
`public/chat.js`, ajouté à la fin du fichier :

```js
const socket = io({ auth: { name } });

socket.on('connect', () => {
  status.textContent = 'connecté';
  status.className = 'on';
});

socket.on('disconnect', () => {
  status.textContent = 'déconnecté, reconnexion…';
  status.className = '';
});
```

La même chose, écrite par une commande qui ajoute ces lignes au fichier (`>>` ajoute à la fin, au lieu de remplacer) :

```bash
cat >> ~/byte-layers/node/chat/public/chat.js <<'EOF'

const socket = io({ auth: { name } });

socket.on('connect', () => {
  status.textContent = 'connecté';
  status.className = 'on';
});

socket.on('disconnect', () => {
  status.textContent = 'déconnecté, reconnexion…';
  status.className = '';
});
EOF
```
````

Rechargez http://localhost:3061/?name=Alice : l'état passe à **connecté**, en vert, et le terminal **Serveur** affiche `Alice connecté`. Ouvrez l'onglet **Network** des outils de développement et rechargez : une requête `socket.io/?EIO=4&transport=polling…` ouvre la session, puis une ligne de type `websocket` prend le relais. Socket.io commence par des requêtes HTTP ordinaires, au cas où WebSocket serait bloqué, puis **passe à WebSocket** dès qu'il le peut.

Fermez l'onglet : le terminal affiche `Alice déconnecté : transport close`.
