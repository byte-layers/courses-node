---
title: "05 - WebSocket avec ws : un canal dans les deux sens"
description: "Node.js 24 a un client WebSocket intégré, mais pas de serveur : vous écrivez la page qui ouvre un canal avec new WebSocket, puis vous installez la bibliothèque ws et écrivez, avec moins de guidage, le serveur WebSocket du guichet, qui pousse chaque numéro et reçoit l'ordre d'appeler le suivant. Puis vous lisez les trames dans l'onglet Réseau."
---

Les SSE vont du serveur vers la page, et c'est tout. Un **WebSocket** ouvre un **canal dans les deux sens** : après une poignée de main en HTTP, la connexion change de protocole, et chacun des deux côtés peut envoyer un message quand il veut, par petits paquets appelés **trames** (*frames*). Le guichet s'en sert pour une chose que les SSE ne savaient pas faire : un bouton de la page **appelle le numéro suivant**, par le même canal qui apporte les numéros.

## 05.1 - Un client WebSocket dans Node.js, mais pas de serveur

Depuis Node.js 22, `WebSocket` est une **globale**, comme dans le navigateur : un programme Node peut se connecter à un serveur WebSocket sans rien installer. En revanche, Node.js n'a pas de **serveur** WebSocket intégré. Vérifiez-le :

```exec
node -p "typeof WebSocket"
```

La commande affiche `function` : le client existe. `node -p` évalue l'expression et affiche le résultat. Cherchez maintenant un serveur dans le module `node:http`, celui qui crée les serveurs :

```exec
node -p "Object.keys(require('node:http')).filter((name) => name.includes('WebSocket'))"
```

Le module n'exporte que `[ 'WebSocket' ]`, et c'est le même client que la globale. Pour accepter des connexions WebSocket, il faut une bibliothèque : la plus utilisée côté Node.js est **`ws`**, qui ne fait que le protocole, sans rien ajouter. D'autres (Socket.io, par exemple) ajoutent leur propre protocole par-dessus.

## 05.2 - La page et son bouton

<!-- goal: implement -->

La page ouvre le canal avec **`new WebSocket(adresse)`**. Le schéma **`ws://`** désigne le protocole WebSocket ; `location.host` vaut `localhost:3060`, le même port que le serveur HTTP. Le serveur enverra des messages JSON de la forme `{"number":7}` : la fonction rangée dans **`onmessage`** les reçoit, texte dans `event.data`, à lire avec `JSON.parse`. Dans l'autre sens, **`socket.send(texte)`** envoie un message au serveur : la page envoie `next` quand on clique le bouton **Appeler le suivant**.

🚧 **À écrire** : créez dans le dossier `~/byte-layers/node/realtime/public` le fichier **websocket.html**, avec le contenu suivant, et complétez les `TODO` du `<script>`.

```html
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Guichet : WebSocket</title>
  <link rel="icon" href="data:,">
  <style>
    body { font-family: system-ui, sans-serif; text-align: center; margin-top: 4rem; }
    #number { font-size: 6rem; font-weight: bold; }
  </style>
</head>
<body>
  <h1>Numéro appelé</h1>
  <p id="number">…</p>
  <p>WebSocket : un canal dans les deux sens</p>
  <button id="next">Appeler le suivant</button>
  <script>
    const display = document.querySelector("#number");

    // TODO : ouvrir le canal avec new WebSocket(`ws://${location.host}`)
    // TODO : à chaque message (onmessage), lire event.data en JSON
    //        (JSON.parse) et écrire son champ number dans display.textContent
    // TODO : au clic sur le bouton #next, envoyer le texte "next" (send)
  </script>
</body>
</html>
```

La page a cette fois un bouton, `#next`.

📖 [`WebSocket`](https://developer.mozilla.org/fr/docs/Web/API/WebSocket) · [son événement `message`](https://developer.mozilla.org/fr/docs/Web/API/WebSocket/message_event) · [`send()`](https://developer.mozilla.org/fr/docs/Web/API/WebSocket/send) (MDN).

```hint
`` const socket = new WebSocket(`ws://${location.host}`); ``, puis `socket.onmessage = (event) => { display.textContent = JSON.parse(event.data).number; };` et `document.querySelector("#next").onclick = () => socket.send("next");`.
```

Le contrôle suivant relit le `<script>` de la page : sa syntaxe, l'ouverture du canal, la lecture des messages en JSON et l'envoi de `next`.

```verify
F=~/byte-layers/node/realtime/public/websocket.html
[ -f "$F" ] || { echo "Il n'y a pas de $F : créez la page avec le contenu ci-dessus."; exit 1; }
JS=$(mktemp).mjs
sed -n '/<script>/,/<\/script>/p' "$F" | sed '1d;$d' > "$JS"
[ -s "$JS" ] || { echo "La page n'a pas de <script> : gardez la balise du squelette."; exit 1; }
node --check "$JS" 2>/dev/null || { echo "Le <script> de websocket.html contient une erreur de syntaxe :"; node --check "$JS" 2>&1 | grep -m1 Error; exit 1; }
grep -q 'TODO' "$F" && { echo "Il reste un TODO dans websocket.html : complétez-le, puis effacez le commentaire."; exit 1; }
grep -q 'new WebSocket(' "$JS" || { echo "Le script n'ouvre pas le canal : new WebSocket(\`ws://\${location.host}\`)."; exit 1; }
grep -q 'ws://' "$JS" || { echo "L'adresse du canal doit commencer par ws:// ."; exit 1; }
grep -Eq "onmessage|addEventListener\(\s*[\"']message" "$JS" || { echo "Le script n'écoute pas les messages : socket.onmessage = (event) => …"; exit 1; }
grep -q 'JSON.parse' "$JS" || { echo "Les messages sont du JSON : JSON.parse(event.data).number."; exit 1; }
grep -Eq "send\(\s*[\"'\`]next[\"'\`]" "$JS" || { echo "Le bouton n'envoie pas next : socket.send(\"next\")."; exit 1; }
echo "La page ouvre le canal, affiche chaque numéro et envoie next au clic."
```

````solution
`~/byte-layers/node/realtime/public/websocket.html`, le `<script>` :

```html
  <script>
    const display = document.querySelector("#number");

    const socket = new WebSocket(`ws://${location.host}`);
    socket.onmessage = (event) => {
      display.textContent = JSON.parse(event.data).number;
    };
    document.querySelector("#next").onclick = () => socket.send("next");
  </script>
```

La page complète, écrite par une commande :

```bash
cat > ~/byte-layers/node/realtime/public/websocket.html <<'EOF'
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Guichet : WebSocket</title>
  <link rel="icon" href="data:,">
  <style>
    body { font-family: system-ui, sans-serif; text-align: center; margin-top: 4rem; }
    #number { font-size: 6rem; font-weight: bold; }
  </style>
</head>
<body>
  <h1>Numéro appelé</h1>
  <p id="number">…</p>
  <p>WebSocket : un canal dans les deux sens</p>
  <button id="next">Appeler le suivant</button>
  <script>
    const display = document.querySelector("#number");

    const socket = new WebSocket(`ws://${location.host}`);
    socket.onmessage = (event) => {
      display.textContent = JSON.parse(event.data).number;
    };
    document.querySelector("#next").onclick = () => socket.send("next");
  </script>
</body>
</html>
EOF
```
````

## 05.3 - Le serveur WebSocket du guichet, avec ws

<!-- goal: implement -->

Cette partie est **moins guidée** : pas de squelette, un cahier des charges et la documentation de `ws`. Le motif est celui des étapes précédentes : envoyer le numéro actuel, s'abonner au compteur, se désabonner quand le client part.

🚧 **À écrire** : installez `ws` dans le projet, en version 8 (`npm install` avec `ws@8`). Puis remplacez le contenu de `websocket.js` pour qu'il exporte `attachWebSocket(server, onConnection)`, qui :

1. crée un **`WebSocketServer`** de `ws` branché sur le serveur HTTP existant (l'option `server`), pour partager son port ;
2. à chaque événement **`connection`**, appelle `onConnection()` (les statistiques), puis envoie au client le numéro actuel, `{"number": …}` en JSON, avec **`socket.send`** ;
3. envoie de même chaque nouveau numéro, avec `counter.onChange` ;
4. sur l'événement **`message`** du client, appelle `counter.next()` si le message est le texte `next` (le message arrive comme un `Buffer` : `toString()` en fait un texte) ;
5. sur l'événement **`close`** du client, se désabonne du compteur.

📖 [`ws` : un serveur partagé avec un serveur HTTP (*external HTTP/S server*)](https://github.com/websockets/ws#external-https-server) · [`new WebSocketServer(options)` et l'événement `connection`](https://github.com/websockets/ws/blob/master/doc/ws.md#new-websocketserveroptions-callback) · [l'événement `message` d'un client](https://github.com/websockets/ws/blob/master/doc/ws.md#event-message).

```hint
`import { WebSocketServer } from 'ws';`, puis `const wss = new WebSocketServer({ server });` et `wss.on('connection', (socket) => { … })`. Dans ce gestionnaire, `socket.send(JSON.stringify({ number: counter.number }))`, et le même abonnement qu'à l'étape 04.
```

Le contrôle suivant vérifie que `ws` est installé, démarre votre serveur sur le port 3069 avec un compteur qui ne bouge pas tout seul, et s'y connecte avec le client WebSocket intégré à Node.js : il attend le numéro actuel, envoie `next`, attend le numéro suivant, puis ferme le canal et demande à `/subscribers` s'il reste un abonné au compteur.

```verify
D=~/byte-layers/node/realtime
cd "$D" 2>/dev/null || { echo "Le dossier $D n'existe pas : reprenez l'étape 01."; exit 1; }
grep -q '"ws": "\^*8\.' package.json || { echo "ws n'est pas dans les dépendances de package.json en version 8 : npm install ws@8 dans $D."; exit 1; }
[ -d node_modules/ws ] || { echo "ws n'est pas installé dans node_modules : relancez npm install dans $D."; exit 1; }
LOG=$(mktemp)
PORT=3069 TICK_MS=600000 node server.js > "$LOG" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null' EXIT
for i in $(seq 1 25); do curl -s -o /dev/null http://localhost:3069/stats && break; sleep 0.2; done
curl -s -o /dev/null http://localhost:3069/stats || { echo "Votre serveur ne démarre pas :"; tail -5 "$LOG"; exit 1; }
node -e '
const socket = new WebSocket("ws://localhost:3069");
const got = [];
const fail = (msg) => { console.log(msg); process.exit(1); };
setTimeout(() => fail(got.length === 0 ? "Connecté, mais aucun message reçu en 2 s : envoyez le numéro actuel dès la connexion." : "Après l’envoi de next, aucun nouveau numéro en 2 s : appelez counter.next() sur le message next."), 2000);
socket.onerror = () => fail("Impossible d’ouvrir ws://localhost:3069 : le WebSocketServer est-il branché sur server ?");
socket.onmessage = (event) => {
  let n; try { n = JSON.parse(event.data).number; } catch {}
  if (!Number.isInteger(n)) fail("Message reçu : " + event.data + " ; attendu : un JSON {\"number\":…}.");
  got.push(n);
  if (got.length === 1) socket.send("next");
  else if (n !== got[0] + 1) fail("Après next, le numéro devrait passer de " + got[0] + " à " + (got[0] + 1) + " ; reçu " + n + ".");
  else {
    socket.close();
    setTimeout(async () => {
      const { subscribers } = await (await fetch("http://localhost:3069/subscribers")).json();
      if (subscribers !== 0) fail("Le client a fermé le canal, mais le compteur garde " + subscribers + " abonné(s) : sur l’événement close du socket, appelez la fonction de désabonnement.");
      console.log("Le serveur WebSocket envoie le numéro " + got[0] + ", reçoit next, pousse " + n + ", et se désabonne à la fermeture.");
      process.exit(0);
    }, 300);
  }
};
' || exit 1
```

````solution
L'installation, dans le premier terminal :

```bash
cd ~/byte-layers/node/realtime && npm install ws@8
```

`websocket.js` :

```js
import { WebSocketServer } from 'ws';
import { counter } from './counter.js';

export function attachWebSocket(server, onConnection) {
  const wss = new WebSocketServer({ server });
  wss.on('connection', (socket) => {
    onConnection();
    socket.send(JSON.stringify({ number: counter.number }));
    const stop = counter.onChange((number) => socket.send(JSON.stringify({ number })));
    socket.on('message', (data) => {
      if (data.toString() === 'next') counter.next();
    });
    socket.on('close', stop);
  });
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/node/realtime/websocket.js <<'EOF'
import { WebSocketServer } from 'ws';
import { counter } from './counter.js';

export function attachWebSocket(server, onConnection) {
  const wss = new WebSocketServer({ server });
  wss.on('connection', (socket) => {
    onConnection();
    socket.send(JSON.stringify({ number: counter.number }));
    const stop = counter.onChange((number) => socket.send(JSON.stringify({ number })));
    socket.on('message', (data) => {
      if (data.toString() === 'next') counter.next();
    });
    socket.on('close', stop);
  });
}
EOF
```
````

## 05.4 - La poignée de main et les trames dans l'onglet Réseau

<!-- goal: run, observe -->

Ouvrez http://localhost:3060/websocket.html et l'onglet **Network**. Cliquez la ligne `localhost`, de type `websocket`, puis regardez deux de ses onglets : **Headers**, la poignée de main, et **Messages**, les trames :

```gallery
- src: assets/05-websocket-headers.png
  caption: "Headers : la requête GET vers ws://localhost:3060/, la réponse 101 Switching Protocols et ses en-têtes Connection: Upgrade et Upgrade: websocket"
- src: assets/05-websocket-messages.png
  caption: "Messages : les numéros reçus (flèche vers le bas) et le texte next envoyé par le bouton (flèche vers le haut)"
```

La connexion a commencé par une requête HTTP ordinaire, avec l'en-tête **`Upgrade: websocket`** ; le serveur a répondu **`101 Switching Protocols`**, et la connexion a changé de protocole. Le statut de la ligne reste `101` : il n'y aura pas d'autre réponse HTTP. Dans **Messages**, chaque numéro arrive dans une trame. Cliquez **Appeler le suivant** : une trame `next` part vers le serveur (flèche vers le haut), et le numéro suivant revient aussitôt, sans attendre les trois secondes.

> 🧪 **Deux onglets, un seul guichet.** Ouvrez la page dans un second onglet, et cliquez le bouton dans l'un d'eux : les deux affichent le nouveau numéro en même temps. Le serveur a prévenu tous les abonnés du compteur, donc toutes les connexions ouvertes.

> ⚖️ **`ws` fait le protocole, et rien de plus.** Si le serveur s'arrête, la page reste figée : `WebSocket` ne se reconnecte pas tout seul, contrairement à `EventSource`. Pas de salons, pas d'accusé de réception non plus : c'est à vous de les écrire, ou de choisir une bibliothèque qui les ajoute, comme Socket.io.

Fermez les onglets de la page avant de passer à la mesure.
