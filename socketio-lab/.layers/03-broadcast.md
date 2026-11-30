---
title: "03 - Envoyer un message et le diffuser à tous"
description: "La page émet un événement message à l'envoi du formulaire ; le serveur le diffuse à tous les clients connectés avec son auteur ; chaque page l'affiche. Essai entre deux fenêtres, Alice et Bob."
---

Une connexion Socket.io transporte des **événements** : un nom, choisi par vous, et des données. Un côté les envoie avec **`emit(nom, données)`**, l'autre les écoute avec **`on(nom, fonction)`**. Le chat n'a besoin que d'un événement, `message`, qui fait l'aller et le retour :

```mermaid
sequenceDiagram
  participant B as Page de Bob
  participant S as Serveur
  participant A as Page d'Alice
  B->>S: emit('message', 'Salut !')
  S->>B: emit('message', { author: 'Bob', text: 'Salut !' })
  S->>A: emit('message', { author: 'Bob', text: 'Salut !' })
```

La page envoie le texte seul ; le serveur, qui sait qui parle (`socket.data.name`), ajoute l'auteur et renvoie le message **à tous**, l'auteur compris.

## 03.1 - Diffuser chaque message à tous les clients

<!-- goal: implement, connect -->

Côté serveur, il y a deux façons d'émettre : **`socket.emit`** n'envoie qu'au client de ce `socket`, **`io.emit`** envoie à **tous** les clients connectés. C'est la seconde qu'il faut pour un chat.

🚧 **À écrire** : dans `server.js`, dans le gestionnaire de `connection`, à côté de celui de `disconnect`, ajoutez le gestionnaire suivant et complétez le `TODO`.

```js
  socket.on('message', (text) => {
    // TODO : io.emit(…) de l'événement 'message' à tous les clients,
    //        avec { author: socket.data.name, text }
  });
```

📖 [Émettre des événements (tutoriel, étape 4)](https://socket.io/docs/v4/tutorial/step-4) · [Diffuser à tous (tutoriel, étape 5)](https://socket.io/docs/v4/tutorial/step-5) · [le pense-bête des `emit`](https://socket.io/docs/v4/emit-cheatsheet/).

```hint
`io.emit('message', { author: socket.data.name, text });` : `{ text }` est la forme courte de `{ text: text }`.
```

Le contrôle suivant démarre votre serveur sur le port 3068, y connecte deux clients, Alice et Bob, fait émettre `message` par Bob, et attend qu'Alice le reçoive avec Bob comme auteur :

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
const client = (name) => io("http://localhost:3068", { auth: { name }, transports: ["websocket"], reconnection: false });
const alice = client("Alice"), bob = client("Bob");
const fail = (msg) => { console.log(msg); process.exit(1); };
setTimeout(() => fail("Alice n’a reçu aucun message en 3 s : le serveur diffuse-t-il avec io.emit(\"message\", …) ?"), 3000);
alice.on("message", (m) => {
  if (!m || m.author !== "Bob" || m.text !== "Salut !") fail("Alice a reçu " + JSON.stringify(m) + " ; attendu : {\"author\":\"Bob\",\"text\":\"Salut !\"}.");
  console.log("Bob a écrit « Salut ! », et Alice l’a reçu avec son auteur."); process.exit(0);
});
let ready = 0;
for (const s of [alice, bob]) s.on("connect", () => { if (++ready === 2) bob.emit("message", "Salut !"); });
' || exit 1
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
  socket.on('message', (text) => {
    io.emit('message', { author: socket.data.name, text });
  });
});
```

La même chose, écrite par une commande qui réécrit tout le fichier :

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
  socket.on('message', (text) => {
    io.emit('message', { author: socket.data.name, text });
  });
});

server.listen(PORT, () => console.log(`Chat sur http://localhost:${PORT}`));
EOF
```
````

## 03.2 - Envoyer depuis le formulaire, afficher ce qui arrive

<!-- goal: implement, connect, run -->

Côté page, deux gestes : à l'envoi du formulaire, **`socket.emit('message', texte)`** ; à la réception de `message`, une ligne de plus dans la liste, avec la fonction `show` qui est déjà en tête du fichier. Le formulaire ne doit pas recharger la page : c'est le rôle de **`event.preventDefault()`**.

🚧 **À écrire** : ajoutez à la fin de `public/chat.js` le code suivant, et complétez les `TODO`.

```js
// TODO : socket.on('message', …) : la fonction reçoit { author, text }
//        et appelle show(…) avec le texte `${author} : ${text}`

document.querySelector('#form').addEventListener('submit', (event) => {
  event.preventDefault();
  // TODO : si input.value n'est pas vide, socket.emit(…) de
  //        l'événement 'message' avec input.value ; puis vider input.value
});
```

📖 [Émettre depuis le client (tutoriel, étape 4)](https://socket.io/docs/v4/tutorial/step-4) · [`socket.emit` côté client](https://socket.io/docs/v4/client-api/#socketemiteventname-args).

```hint
`` socket.on('message', ({ author, text }) => show(`${author} : ${text}`)); `` : les accolades dans les paramètres extraient les deux champs de l'objet reçu.
```

Le contrôle suivant relit `public/chat.js` : l'écoute de `message` et son émission.

```verify
F=~/byte-layers/node/chat/public/chat.js
[ -f "$F" ] || { echo "Il n'y a pas de $F : reprenez l'étape 01."; exit 1; }
node --check "$F" 2>/dev/null || { echo "chat.js contient une erreur de syntaxe :"; node --check "$F" 2>&1 | grep -m1 Error; exit 1; }
grep -Eq "socket\.on\(\s*['\"]message['\"]" "$F" || { echo "chat.js n'écoute pas l'événement message : socket.on('message', …)."; exit 1; }
grep -Eq "socket\.emit\(\s*['\"]message['\"]" "$F" || { echo "chat.js n'émet pas l'événement message à l'envoi du formulaire : socket.emit('message', …)."; exit 1; }
grep -q 'preventDefault' "$F" || { echo "Sans event.preventDefault(), l'envoi du formulaire recharge la page."; exit 1; }
echo "La page émet message à l'envoi, et affiche chaque message reçu."
```

````solution
`public/chat.js`, ajouté à la fin du fichier :

```js
socket.on('message', ({ author, text }) => show(`${author} : ${text}`));

document.querySelector('#form').addEventListener('submit', (event) => {
  event.preventDefault();
  if (input.value) socket.emit('message', input.value);
  input.value = '';
});
```

La même chose, écrite par une commande qui ajoute ces lignes au fichier :

```bash
cat >> ~/byte-layers/node/chat/public/chat.js <<'EOF'

socket.on('message', ({ author, text }) => show(`${author} : ${text}`));

document.querySelector('#form').addEventListener('submit', (event) => {
  event.preventDefault();
  if (input.value) socket.emit('message', input.value);
  input.value = '';
});
EOF
```
````

Ouvrez deux fenêtres côte à côte : http://localhost:3061/?name=Alice et http://localhost:3061/?name=Bob. Écrivez dans l'une, puis dans l'autre : chaque message apparaît dans les deux fenêtres, avec son auteur.

```gallery
- src: assets/03-chat-alice.png
  caption: "La fenêtre d'Alice : connectée, ses messages et ceux de Bob"
- src: assets/03-chat-bob.png
  caption: "La fenêtre de Bob, au même moment : les mêmes messages, dans le même ordre"
```

Les deux listes sont identiques : chaque message a fait le tour par le serveur, qui l'a renvoyé à tous, l'auteur compris. Dans l'onglet **Network**, ligne `websocket`, onglet **Messages**, chaque message apparaît comme une trame de la forme `42["message",{"author":"Bob","text":"Salut !"}]` : le nom de l'événement et ses données, en JSON, précédés de deux chiffres qui sont le protocole de Socket.io (`4` : un message, `2` : un événement).
