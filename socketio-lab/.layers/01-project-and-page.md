---
title: "01 - Le projet, Socket.io installé et la page du chat"
description: "Créer le projet dans ~/byte-layers/node/chat, installer Express et Socket.io, recevoir la page du chat et le serveur Express qui la sert, puis lancer le serveur avec node --watch."
---

Cette étape prépare le chat sans encore rien de temps réel : le projet, ses deux dépendances, une page et le serveur qui la sert. Seule l'installation est à faire vous-même ; le reste est du **support**, que le bouton ▶ lance.

## 01.1 - Créer le projet

Le dossier du lab, puis un `package.json` en modules ES :

```exec
mkdir -p ~/byte-layers/node/chat/public && cd ~/byte-layers/node/chat && npm init -y && npm pkg set type=module
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `mkdir -p ~/byte-layers/node/chat/public` | crée le dossier du lab et son sous-dossier `public`, pour la page ; `-p` crée aussi les parents, sans erreur s'ils existent |
> | `cd ~/byte-layers/node/chat` | se place dans le dossier du lab |
> | `npm init -y` | écrit un `package.json` sans poser de questions |
> | `npm pkg set type=module` | y ajoute `"type": "module"`, pour écrire `import` et `export` |
> | `&&` | la commande suivante ne part que si la précédente a réussi |

## 01.2 - Installer Express et Socket.io

<!-- goal: install -->

Le chat a besoin de deux paquets. **Express** sert la page. **Socket.io** s'installe en deux moitiés : le paquet `socket.io` est le **serveur**, et il fournit lui-même au navigateur le **client**, à l'adresse `/socket.io/socket.io.js` ; il n'y a donc rien d'autre à installer pour la page.

🚧 **À écrire** : dans `~/byte-layers/node/chat`, installez avec `npm install` les paquets `express` en version 5 et `socket.io` en version 4 (la syntaxe `paquet@version`).

📖 [Installer Socket.io côté serveur](https://socket.io/docs/v4/server-installation/) · [`npm install <nom>@<version>`](https://docs.npmjs.com/cli/v11/commands/npm-install).

```hint
Une seule commande suffit : `npm install`, suivi des deux paquets, chacun avec `@` et son numéro de version majeure.
```

Le contrôle suivant vérifie les deux dépendances dans `package.json` et leur présence dans `node_modules` :

```verify
D=~/byte-layers/node/chat
[ -f "$D/package.json" ] || { echo "Il n'y a pas de package.json dans $D : lancez le bloc de la section 01.1."; exit 1; }
grep -q '"express": "\^*5\.' "$D/package.json" || { echo "express n'est pas dans les dépendances en version 5 : npm install express@5, dans $D."; exit 1; }
grep -q '"socket.io": "\^*4\.' "$D/package.json" || { echo "socket.io n'est pas dans les dépendances en version 4 : npm install socket.io@4, dans $D."; exit 1; }
[ -f "$D/node_modules/socket.io/client-dist/socket.io.js" ] || { echo "socket.io n'est pas installé dans node_modules : relancez npm install dans $D."; exit 1; }
echo "Express 5 et Socket.io 4 sont installés."
```

````solution
```bash
cd ~/byte-layers/node/chat && npm install express@5 socket.io@4
```
````

Ouvrez `package.json` : la rubrique `dependencies` contient maintenant les deux paquets. npm a aussi installé leurs propres dépendances dans `node_modules`, dont `engine.io`, la couche de transport de Socket.io.

## 01.3 - La page du chat

Cette section est un **support** : le bloc suivant écrit la page `~/byte-layers/node/chat/public/index.html`.

```exec
cat > ~/byte-layers/node/chat/public/index.html <<'EOF'
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Chat</title>
  <link rel="icon" href="data:,">
  <style>
    body { font-family: system-ui, sans-serif; margin: 0; padding: 1rem; }
    header { display: flex; gap: 1rem; align-items: center; flex-wrap: wrap; }
    #status { padding: 0.2rem 0.6rem; border-radius: 1rem; background: #fde2e4; }
    #status.on { background: #d8f3dc; }
    #messages { list-style: none; padding: 0; min-height: 12rem; }
    #messages li { padding: 0.3rem 0; border-bottom: 1px solid #eee; }
    form { display: flex; gap: 0.5rem; }
    #input { flex: 1; }
  </style>
</head>
<body>
  <header>
    <strong id="me"></strong>
    <label>Salon
      <select id="room">
        <option value="general">général</option>
        <option value="node">node</option>
      </select>
    </label>
    <span id="status">déconnecté</span>
    <button id="cut" type="button">Couper la connexion</button>
  </header>
  <ul id="messages"></ul>
  <form id="form">
    <input id="input" autocomplete="off" placeholder="Votre message">
    <button>Envoyer</button>
  </form>
  <script src="/socket.io/socket.io.js"></script>
  <script src="chat.js"></script>
</body>
</html>
EOF
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cat > ~/byte-layers/node/chat/public/index.html` | écrit dans ce fichier, créé ou remplacé, ce que `cat` reçoit |
> | `<<'EOF'` … `EOF` | un *here-document* : les lignes entre les deux marqueurs sont données à `cat` telles quelles ; les guillemets autour du premier `EOF` empêchent le shell d'interpréter les `$` du texte |

La page a un nom (`#me`), un choix de salon (`#room`, utile à l'étape 04), l'état de la connexion (`#status`), un bouton pour couper la connexion (`#cut`, utile à l'étape 05), la liste des messages et un formulaire. Elle charge deux scripts : **`/socket.io/socket.io.js`**, le client que le serveur Socket.io fournira, et `chat.js`, le vôtre.

Le bloc suivant écrit le début de `~/byte-layers/node/chat/public/chat.js` : il lit le nom dans l'adresse (`?name=Alice`), l'affiche, et prépare une fonction `show` qui ajoute une ligne à la liste. Le code Socket.io viendra à la suite, à partir de l'étape 02.

```exec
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
EOF
```

## 01.4 - Le serveur Express

Toujours du **support** : le serveur sert le dossier `public` avec `express.static`. Une différence avec une application Express habituelle : au lieu de `app.listen`, il crée lui-même le serveur HTTP de Node avec **`createServer(app)`**, et c'est ce serveur qui écoute. Socket.io a besoin de ce serveur-là pour s'y brancher, à l'étape suivante.

```exec
cat > ~/byte-layers/node/chat/server.js <<'EOF'
import { createServer } from 'node:http';
import express from 'express';

const PORT = Number(process.env.PORT ?? 3061);
const app = express();
const server = createServer(app);

app.use(express.static(`${import.meta.dirname}/public`));

server.listen(PORT, () => console.log(`Chat sur http://localhost:${PORT}`));
EOF
```

`import.meta.dirname` est le dossier du fichier `server.js` : la page est trouvée quel que soit le dossier d'où vous lancez le serveur.

## 01.5 - Lancer le serveur et ouvrir la page

<!-- goal: run -->

Ouvrez un deuxième terminal, que ce lab appelle **Serveur**, et lancez-y le serveur. `--watch` le relance à chaque fichier enregistré :

```bash
cd ~/byte-layers/node/chat && node --watch server.js
```

Il affiche `Chat sur http://localhost:3061`. Ouvrez http://localhost:3061/?name=Alice : la page affiche le nom **Alice** et l'état **déconnecté**. La console des outils de développement signale que `/socket.io/socket.io.js` est introuvable (`404`) : Socket.io n'est pas encore branché sur le serveur.

```acknowledge
La page du chat s'affiche, déconnectée
```
