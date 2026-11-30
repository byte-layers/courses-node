---
title: "04 - Des salons : chacun ne reçoit que les messages de son salon"
description: "Partie moins guidée : un événement join qui fait entrer un client dans un salon (et sortir du précédent), des messages diffusés au seul salon de leur auteur avec io.to(), et la page qui rejoint le salon choisi. Essai : Alice dans node, Bob dans général."
---

Tout le monde reçoit tout : c'est vite trop. Socket.io range les clients dans des **salons** (*rooms*) : un salon est un nom, et un client peut y entrer ou en sortir. Une émission **`io.to(salon).emit(…)`** n'atteint que les clients de ce salon. Les salons n'existent que **côté serveur** : la page ne voit pas qui est dans quel salon, elle demande seulement à y entrer.

## 04.1 - Rejoindre un salon, et ne parler qu'à lui

<!-- goal: implement, connect -->

Cette partie est **moins guidée** : un cahier des charges, les fonctions à utiliser et leur documentation, sans squelette. Le motif des événements est celui de l'étape 03.

| Pièce | Où | Rôle |
|---|---|---|
| `socket.join(salon)` | serveur | fait entrer ce client dans le salon ; le salon est créé à la première entrée |
| `socket.leave(salon)` | serveur | l'en fait sortir ; le salon disparaît quand il est vide |
| `io.to(salon).emit(nom, données)` | serveur | émet aux seuls clients du salon |

🚧 **À écrire**, côté serveur, dans `server.js`, dans le gestionnaire de `connection` :

1. un gestionnaire de l'événement **`join`**, qui reçoit le nom d'un salon : il fait sortir le client du salon où il était (rangé dans `socket.data.room`, s'il y en a un), le fait entrer dans le nouveau, range ce nom dans `socket.data.room`, et répond **à ce seul client** l'événement **`joined`** avec le nom du salon ;
2. le gestionnaire de `message` diffuse désormais au seul salon de l'auteur, avec `io.to(…)`, et ignore le message si l'auteur n'est dans aucun salon.

🚧 **À écrire**, côté page, dans `public/chat.js` :

3. à chaque connexion (`connect`), la page émet `join` avec le salon choisi dans la liste (`room.value`) ;
4. quand l'utilisateur change de salon (l'événement `change` de `room`), la page émet `join` avec le nouveau choix ;
5. à la réception de `joined`, la page affiche, avec `show`, une ligne `Vous êtes dans le salon …`.

📖 [Les salons (*rooms*)](https://socket.io/docs/v4/rooms/) · [`socket.join`](https://socket.io/docs/v4/server-api/#socketjoinroom) · [`socket.leave`](https://socket.io/docs/v4/server-api/#socketleaveroom) · [`io.to`](https://socket.io/docs/v4/server-api/#servertoroom).

```hint
Côté serveur : `socket.on('join', (room) => { if (socket.data.room) socket.leave(socket.data.room); socket.join(room); socket.data.room = room; socket.emit('joined', room); });`. Le message : `io.to(socket.data.room).emit('message', …)`.
```

```hint
Côté page, le gestionnaire de `connect` gagne une ligne, `socket.emit('join', room.value);`, et le choix du salon s'écoute avec `room.addEventListener('change', () => …)`.
```

Le contrôle suivant démarre votre serveur sur le port 3068 et y connecte trois clients : Alice et Carol dans `general`, Bob dans `node`. Carol écrit : Alice doit recevoir le message, Bob ne doit rien recevoir. Puis il relit `public/chat.js`.

```verify
D=~/byte-layers/node/chat
cd "$D" 2>/dev/null || { echo "Le dossier $D n'existe pas : reprenez l'étape 01."; exit 1; }
LOG=$(mktemp)
PORT=3068 node server.js > "$LOG" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null' EXIT
for i in $(seq 1 25); do curl -s -o /dev/null http://localhost:3068/ && break; sleep 0.2; done
curl -s -o /dev/null http://localhost:3068/ || { echo "Votre serveur ne démarre pas :"; tail -5 "$LOG"; exit 1; }
node --input-type=module -e '
const code = (await import("node:fs")).readFileSync("node_modules/socket.io/client-dist/socket.io.esm.min.js", "utf8");
const { io } = await import("data:text/javascript," + encodeURIComponent(code));
const fail = (msg) => { console.log(msg); process.exit(1); };
const join = (name, room) => new Promise((resolve) => {
  const s = io("http://localhost:3068", { auth: { name }, transports: ["websocket"], reconnection: false });
  s.got = [];
  s.on("message", (m) => s.got.push(m));
  s.on("joined", (r) => { if (r !== room) fail(name + " a reçu joined avec « " + r + " » au lieu de « " + room + " »."); resolve(s); });
  s.on("connect", () => s.emit("join", room));
  setTimeout(() => fail(name + " a émis join(\"" + room + "\") sans recevoir joined en 2 s."), 2000);
});
const alice = await join("Alice", "general"), bob = await join("Bob", "node"), carol = await join("Carol", "general");
carol.emit("message", "Qui vient au café ?");
await new Promise((r) => setTimeout(r, 600));
if (!alice.got.some((m) => m.author === "Carol")) fail("Alice, dans le même salon que Carol, n’a pas reçu son message : diffusez avec io.to(socket.data.room).emit(…).");
if (bob.got.length) fail("Bob, dans le salon node, a reçu le message de Carol, écrit dans general : il faut io.to(…), pas io.emit.");
console.log("Carol écrit dans general : Alice reçoit, Bob, dans node, ne reçoit rien.");
process.exit(0);
' || exit 1
F=public/chat.js
node --check "$F" 2>/dev/null || { echo "chat.js contient une erreur de syntaxe :"; node --check "$F" 2>&1 | grep -m1 Error; exit 1; }
grep -Eq "emit\(\s*['\"]join['\"]" "$F" || { echo "chat.js n'émet pas join : socket.emit('join', room.value), à la connexion et au changement de salon."; exit 1; }
grep -Eq "['\"]change['\"]" "$F" || { echo "chat.js n'écoute pas le changement de salon : room.addEventListener('change', …)."; exit 1; }
grep -Eq "socket\.on\(\s*['\"]joined['\"]" "$F" || { echo "chat.js n'écoute pas joined pour afficher le salon rejoint."; exit 1; }
echo "La page rejoint le salon choisi, et l'affiche."
```

````solution
`server.js`, le gestionnaire de `connection` complet :

```js
io.on('connection', (socket) => {
  socket.data.name = socket.handshake.auth.name || 'anonyme';
  console.log(`${socket.data.name} connecté`);
  socket.on('disconnect', (reason) => {
    console.log(`${socket.data.name} déconnecté : ${reason}`);
  });
  socket.on('join', (room) => {
    if (socket.data.room) socket.leave(socket.data.room);
    socket.join(room);
    socket.data.room = room;
    socket.emit('joined', room);
  });
  socket.on('message', (text) => {
    if (!socket.data.room) return;
    io.to(socket.data.room).emit('message', { author: socket.data.name, text });
  });
});
```

`public/chat.js`, la partie Socket.io, qui suit la fonction `show` :

```js
const socket = io({ auth: { name } });

socket.on('connect', () => {
  status.textContent = 'connecté';
  status.className = 'on';
  socket.emit('join', room.value);
});

socket.on('disconnect', () => {
  status.textContent = 'déconnecté, reconnexion…';
  status.className = '';
});

socket.on('joined', (joined) => show(`Vous êtes dans le salon ${joined}`));
socket.on('message', ({ author, text }) => show(`${author} : ${text}`));

room.addEventListener('change', () => socket.emit('join', room.value));

document.querySelector('#form').addEventListener('submit', (event) => {
  event.preventDefault();
  if (input.value) socket.emit('message', input.value);
  input.value = '';
});
```

Les deux fichiers complets, écrits par une commande :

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
  socket.on('join', (room) => {
    if (socket.data.room) socket.leave(socket.data.room);
    socket.join(room);
    socket.data.room = room;
    socket.emit('joined', room);
  });
  socket.on('message', (text) => {
    if (!socket.data.room) return;
    io.to(socket.data.room).emit('message', { author: socket.data.name, text });
  });
});

server.listen(PORT, () => console.log(`Chat sur http://localhost:${PORT}`));
EOF
cat > ~/byte-layers/node/chat/public/chat.js <<'EOF'
const name = new URLSearchParams(location.search).get('name') || 'anonyme';
const messages = document.querySelector('#messages');
const status = document.querySelector('#status');
const room = document.querySelector('#room');
const input = document.querySelector('#input');
document.querySelector('#me').textContent = name;

function show(text) {
  const li = document.createElement('li');
  li.textContent = text;
  messages.append(li);
}

const socket = io({ auth: { name } });

socket.on('connect', () => {
  status.textContent = 'connecté';
  status.className = 'on';
  socket.emit('join', room.value);
});

socket.on('disconnect', () => {
  status.textContent = 'déconnecté, reconnexion…';
  status.className = '';
});

socket.on('joined', (joined) => show(`Vous êtes dans le salon ${joined}`));
socket.on('message', ({ author, text }) => show(`${author} : ${text}`));

room.addEventListener('change', () => socket.emit('join', room.value));

document.querySelector('#form').addEventListener('submit', (event) => {
  event.preventDefault();
  if (input.value) socket.emit('message', input.value);
  input.value = '';
});
EOF
```
````

## 04.2 - Deux fenêtres, deux salons

<!-- goal: run -->

Rechargez les deux fenêtres. Chacune affiche `Vous êtes dans le salon general`. Dans la fenêtre d'Alice, choisissez le salon **node**, puis écrivez de part et d'autre :

```gallery
- src: assets/04-rooms-alice.png
  caption: "Alice est passée dans le salon node : elle voit son message, mais plus ceux que Bob écrit dans général"
- src: assets/04-rooms-bob.png
  caption: "Bob, resté dans général, ne reçoit plus les messages d'Alice"
```

Les messages ne traversent plus d'un salon à l'autre. Remettez Alice dans **général** : elle reçoit de nouveau ceux de Bob, mais pas ceux d'avant. Socket.io ne garde rien : un message n'arrive qu'aux clients présents dans le salon au moment où il part. Un historique demanderait une base de données, que le tutoriel de Socket.io ajoute à son étape 7.

> ⚖️ **Le client choisit son salon.** Ici, n'importe quelle page peut émettre `join` avec n'importe quel nom et lire ce salon. Dans une vraie application, le serveur vérifie d'abord que l'utilisateur, authentifié, a le droit d'y entrer.
