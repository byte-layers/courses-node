---
title: "05 - La reconnexion : couper le serveur, puis la connexion"
description: "Arrêter le serveur et voir le client se reconnecter seul, puis rejoindre son salon perdu ; activer la reprise de session (connectionStateRecovery) pour qu'une courte coupure rende les messages manqués. Récap et nettoyage."
---

Une connexion temps réel finit toujours par tomber : un serveur qui redémarre, un Wi-Fi qui décroche, un ordinateur qui se met en veille. Le client Socket.io **se reconnecte tout seul**, en réessayant à intervalles croissants. Reste à savoir ce qui est perdu en route.

## 05.1 - 🧪 Le serveur redémarre : reconnecté, mais sans salon

<!-- goal: run -->

Gardez les deux fenêtres ouvertes, Alice et Bob dans le salon **général**. Dans le terminal **Serveur**, arrêtez le serveur (Ctrl+C). Les deux pages passent à **déconnecté, reconnexion…**, et l'onglet **Network** montre des tentatives en échec, de plus en plus espacées. Relancez le serveur :

```bash
cd ~/byte-layers/node/chat && node --watch server.js
```

Quelques secondes plus tard, les deux pages repassent à **connecté**, sans rechargement, et chacune affiche de nouveau `Vous êtes dans le salon general`. Le terminal montre deux nouvelles connexions.

Que s'est-il passé ? Le serveur relancé ne sait plus rien : ses salons et ses `socket.data` vivaient en mémoire. Le client, lui, s'est reconnecté avec une **nouvelle session**, et a reçu de nouveau l'événement `connect`. C'est parce que la page émet `join` **dans le gestionnaire de `connect`**, et pas une seule fois au chargement, que chacun a retrouvé son salon. Les messages envoyés pendant la coupure, eux, sont perdus.

```acknowledge
Les deux pages se sont reconnectées et ont retrouvé leur salon
```

## 05.2 - Une coupure courte : reprendre la session et les messages manqués

<!-- goal: implement, connect -->

Quand c'est la connexion qui tombe, et pas le serveur, Socket.io peut faire mieux : la **reprise de session** (*connection state recovery*). Le serveur garde pendant deux minutes, par défaut, l'identité du client, ses salons, ses `socket.data` et les messages qu'il a manqués ; si le client revient à temps, il **reprend** sa session au lieu d'en ouvrir une nouvelle, et reçoit ce qu'il a manqué. La page le sait grâce à **`socket.recovered`**, qui vaut `true` après une reprise.

Le bouton **Couper la connexion** de la page doit fermer la connexion réseau sans prévenir, comme un Wi-Fi qui décroche. Pour cela, il ne faut pas appeler `socket.disconnect()`, qui est un départ volontaire et ne se reconnecte pas : il faut fermer la **couche de transport** du client, le moteur (*engine*) que le `socket` garde dans son gestionnaire de connexion, `socket.io`. Le client se reconnecte alors tout seul, environ une seconde plus tard.

🚧 **À écrire**, dans `server.js` : passez au constructeur `new Server(server, …)` un second argument, les options, qui active la reprise de session avec ses réglages par défaut ; le nom de l'option et sa valeur sont dans la section *Usage* de la documentation ci-dessous. Dans le `console.log` de la connexion, indiquez aussi si c'est une reprise, avec `socket.recovered`.

🚧 **À écrire**, dans `public/chat.js` :

1. dans le gestionnaire de `connect`, n'émettre `join` que si la session **n'a pas** été reprise (`socket.recovered` vaut `false`) : après une reprise, le serveur a gardé le salon ; écrire dans l'état `connecté (reprise)` quand elle l'a été ;
2. au clic sur le bouton `#cut`, fermer le moteur de transport du client, comme décrit plus haut, sans passer par `socket.disconnect()`.

📖 [La reprise de session (*connection state recovery*)](https://socket.io/docs/v4/connection-state-recovery) · [La reprise dans le tutoriel (étape 6)](https://socket.io/docs/v4/tutorial/step-6) · [`socket.recovered`](https://socket.io/docs/v4/connection-state-recovery#usage).

```hint
Côté serveur, l'option s'appelle `connectionStateRecovery`, et un objet vide garde ses réglages par défaut : `const io = new Server(server, { connectionStateRecovery: {} });`.
```

```hint
Côté page : `if (!socket.recovered) socket.emit('join', room.value);`, et `status.textContent = socket.recovered ? 'connecté (reprise)' : 'connecté';`. Le bouton : `socket.io.engine.close()`.
```

Le contrôle suivant démarre votre serveur sur le port 3068, met Alice et Bob dans `general`, coupe la connexion d'Alice, fait écrire Bob pendant la coupure, et attend qu'Alice reprenne sa session et reçoive le message manqué. Puis il relit `public/chat.js`.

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
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const fail = (msg) => { console.log(msg); process.exit(1); };
const client = (name) => {
  const s = io("http://localhost:3068", { auth: { name }, transports: ["websocket"] });
  s.got = [];
  s.on("message", (m) => s.got.push(m.text));
  s.on("connect", () => { if (!s.recovered) s.emit("join", "general"); });
  return s;
};
const alice = client("Alice"), bob = client("Bob");
await sleep(700);
alice.io.engine.close();
await sleep(150);
bob.emit("message", "pendant la coupure");
await sleep(2800);
if (!alice.connected) fail("Alice ne s’est pas reconnectée en 3 s.");
if (!alice.recovered) fail("Alice s’est reconnectée avec une nouvelle session : passez { connectionStateRecovery: {} } à new Server(…).");
if (!alice.got.includes("pendant la coupure")) fail("Alice a repris sa session mais n’a pas reçu le message envoyé pendant la coupure.");
console.log("Alice a repris sa session après la coupure, et reçu le message de Bob qu’elle avait manqué.");
process.exit(0);
' || exit 1
F=public/chat.js
node --check "$F" 2>/dev/null || { echo "chat.js contient une erreur de syntaxe :"; node --check "$F" 2>&1 | grep -m1 Error; exit 1; }
grep -Eq "if\s*\(\s*!\s*socket\.recovered" "$F" || { echo "chat.js n'émet pas join sous condition : if (!socket.recovered) socket.emit('join', …), pour ne pas rejoindre de nouveau après une reprise."; exit 1; }
grep -q 'connecté (reprise)' "$F" || { echo "L'état n'indique pas la reprise : écrivez « connecté (reprise) » quand socket.recovered vaut true."; exit 1; }
grep -q 'engine.close()' "$F" || { echo "Le bouton #cut n'appelle pas socket.io.engine.close()."; exit 1; }
echo "La page distingue une reprise d'une nouvelle session, et son bouton coupe la connexion."
```

````solution
`server.js`, la création du serveur Socket.io :

```js
const io = new Server(server, { connectionStateRecovery: {} });
```

`server.js`, le début du gestionnaire de `connection` :

```js
io.on('connection', (socket) => {
  socket.data.name = socket.handshake.auth.name || 'anonyme';
  console.log(`${socket.data.name} connecté (${socket.recovered ? 'reprise' : 'nouvelle session'})`);
```

`public/chat.js`, le gestionnaire de `connect` :

```js
socket.on('connect', () => {
  status.textContent = socket.recovered ? 'connecté (reprise)' : 'connecté';
  status.className = 'on';
  if (!socket.recovered) socket.emit('join', room.value);
});
```

`public/chat.js`, le bouton, à la fin du fichier :

```js
document.querySelector('#cut').addEventListener('click', () => {
  socket.io.engine.close();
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
const io = new Server(server, { connectionStateRecovery: {} });

app.use(express.static(`${import.meta.dirname}/public`));

io.on('connection', (socket) => {
  socket.data.name = socket.handshake.auth.name || 'anonyme';
  console.log(`${socket.data.name} connecté (${socket.recovered ? 'reprise' : 'nouvelle session'})`);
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
  status.textContent = socket.recovered ? 'connecté (reprise)' : 'connecté';
  status.className = 'on';
  if (!socket.recovered) socket.emit('join', room.value);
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

document.querySelector('#cut').addEventListener('click', () => {
  socket.io.engine.close();
});
EOF
```
````

## 05.3 - Couper la connexion d'Alice pendant que Bob écrit

<!-- goal: run -->

Rechargez les deux fenêtres. Dans celle d'Alice, cliquez **Couper la connexion**, puis, tout de suite, écrivez un message dans celle de Bob. Une seconde plus tard, Alice affiche **connecté (reprise)**, et le message de Bob apparaît dans sa liste, comme s'il n'y avait pas eu de coupure. Le terminal **Serveur** écrit `Alice déconnecté : transport close`, puis `Alice connecté (reprise)`.

```gallery
- src: assets/05-recovery-alice.png
  caption: "Alice après la coupure : connectée (reprise), avec le message que Bob a écrit pendant qu'elle était déconnectée"
- src: assets/05-recovery-bob.png
  caption: "Bob a écrit pendant la coupure d'Alice, sans rien remarquer"
```

Arrêtez maintenant le serveur et relancez-le, comme en 05.1 : l'état repasse à **connecté**, sans « reprise ». Le serveur relancé n'a plus les sessions en mémoire : la reprise ne couvre que les coupures du réseau, pas un redémarrage. Avec plusieurs serveurs, ou pour survivre à un redémarrage, Socket.io garde ces sessions dans un stockage partagé (un *adapter*, Redis par exemple), au-delà de ce lab.

## Récap

- Socket.io a deux moitiés : le **serveur** (`new Server(server)`), branché sur le serveur HTTP, qui fournit lui-même le **client** à la page (`/socket.io/socket.io.js`, puis `io()`).
- Les deux côtés échangent des **événements nommés** : `emit(nom, données)` d'un côté, `on(nom, fonction)` de l'autre. Le serveur reçoit un `socket` par client, et y range ce qu'il sait de lui (`socket.data`).
- **`socket.emit`** parle à un client, **`io.emit`** à tous, **`io.to(salon).emit`** aux clients d'un **salon** ; `socket.join` et `socket.leave` font entrer et sortir, côté serveur seulement.
- Le client **se reconnecte tout seul** ; après un redémarrage du serveur, c'est une nouvelle session, d'où le `join` dans le gestionnaire de `connect`. Avec **`connectionStateRecovery`**, une courte coupure du réseau **reprend** la session et rend les messages manqués (`socket.recovered`).
- Ce que Socket.io ajoute à WebSocket a un prix : son propre protocole (les trames `42[…]`), qu'un client WebSocket ordinaire ne parle pas.

## Nettoyage

Arrêtez le serveur dans le terminal **Serveur** (Ctrl+C), et fermez les fenêtres du chat. Le lab ne laisse rien hors de son dossier : pour tout effacer, supprimez `~/byte-layers/node/chat`.

```bash
rm -r ~/byte-layers/node/chat
```
