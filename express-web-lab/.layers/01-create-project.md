---
title: "01 - Créer le projet Express"
description: "Créer le projet dans un dossier vide, installer Express 5 et EJS, écrire une application d'une route, la lancer avec node --watch, et lire ce qu'Express ajoute seul à la réponse."
---

Un projet Express est un projet Node.js ordinaire, avec un paquet de plus : `express`. Cette étape le crée depuis un dossier vide, installe Express et le moteur de vues EJS, puis écrit la plus petite application possible : une route, `GET /`, et l'écoute sur le port 3044.

## 01.1 - Créer le projet et installer Express

<!-- goal: create -->

Le dossier du lab et son `package.json` :

```exec
mkdir -p ~/byte-layers/node/express-web && cd ~/byte-layers/node/express-web && npm init -y > /dev/null && npm pkg set type=module
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `mkdir -p ~/byte-layers/node/express-web && cd …` | crée le dossier du lab, sans erreur s'il existe déjà, et s'y place |
> | `npm init -y > /dev/null` | écrit un `package.json` avec les valeurs par défaut, sans rien afficher |
> | `npm pkg set type=module` | ajoute `"type": "module"` : les fichiers `.js` s'écrivent avec `import` et `export` |

🚧 **À faire** : dans ce dossier, installez avec **`npm install`** les deux paquets du site : **`express`** pour le serveur, **`ejs`** pour les pages, dont l'étape 03 se servira. npm les télécharge dans `node_modules` et les note dans les `dependencies` du `package.json`.

npm finit par `found 0 vulnerabilities`. Ouvrez `package.json` : ses `dependencies` citent `"express": "^5.3.0"` (ou plus récent) et `"ejs": "^7.0.2"`. Le `^5` compte : beaucoup de tutoriels sont encore écrits pour Express 4, et quelques écritures ont changé (le bit [Express : routes, middlewares, vues et formulaires](https://byte-layers.com/fr/bits/express-basics) les liste). Le lab est écrit pour Express 5. Aucun paquet `body-parser` à installer : la lecture des formulaires est incluse dans Express.

```verify
D=~/byte-layers/node/express-web
[ -f "$D/package.json" ] || { echo "Pas de package.json dans $D : relancez la commande de 01.1."; exit 1; }
cd "$D" && node -e 'const p = require("./package.json"); process.exit(p.type === "module" ? 0 : 1)' || { echo "Le package.json doit contenir \"type\": \"module\" (npm pkg set type=module)."; exit 1; }
v=$(cd "$D" && node -p 'require("express/package.json").version' 2>/dev/null) || { echo "Express n'est pas installé : npm install express ejs dans $D."; exit 1; }
[ "${v%%.*}" -ge 5 ] || { echo "Express $v est installé ; le lab demande Express 5 : npm install express@5."; exit 1; }
[ -f "$D/node_modules/ejs/package.json" ] || { echo "EJS n'est pas installé : npm install ejs dans $D."; exit 1; }
echo "Projet prêt : Express $v et EJS installés."
```

````solution
La commande :

```bash
cd ~/byte-layers/node/express-web && npm install express ejs
```
````

## 01.2 - Une première route, et lancer le site

<!-- goal: implement, run -->

🚧 **À écrire** : créez `~/byte-layers/node/express-web/app.js`, une application **`express()`** qui répond `<h1>Emprunts de la bibliothèque</h1>` à `GET /` (une route **`app.get`**, une réponse **`res.send`**), puis se met à l'écoute avec **`app.listen`** et écrit `Site prêt : http://localhost:3044` dans le terminal. Le port se range en tête du fichier : `const PORT = Number(process.env.PORT ?? 3044);` prend la variable d'environnement `PORT` quand elle existe, 3044 sinon. Les contrôles s'en servent pour lancer leur propre copie du site.

📖 [Hello world (Express)](https://expressjs.com/en/starter/hello-world.html) · [app.get](https://expressjs.com/en/5x/api/application/#appget) · [res.send](https://expressjs.com/en/5x/api/response/#ressend).

```hint
Cinq lignes utiles : `import express from "express";`, la ligne du port, `const app = express();`, la route `app.get("/", (req, res) => { … })`, puis `app.listen(PORT, () => { console.log(…); });`.
```

Lancez le site. Le bloc suivant reste occupé tant que le serveur tourne : **copiez-le** dans un terminal à part plutôt que de le lancer avec ▶. **`node --watch`** relance le site chaque fois que vous enregistrez un fichier importé par `app.js` : vous ne le redémarrerez plus de tout le lab.

```bash
cd ~/byte-layers/node/express-web && node --watch app.js
```

Le terminal affiche `Site prêt : http://localhost:3044`. Le contrôle suivant lance **sa propre copie** de votre `app.js`, sur le port 3049, le temps de ses requêtes, puis l'arrête : votre site du port 3044 peut continuer de tourner.

```verify
cd ~/byte-layers/node/express-web 2>/dev/null || { echo "Le dossier ~/byte-layers/node/express-web n'existe pas : reprenez l'étape 01."; exit 1; }
LOG=$(mktemp)
PORT=3049 node app.js > "$LOG" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null' EXIT
B=http://localhost:3049
for i in $(seq 1 25); do curl -s -o /dev/null "$B/" && break; sleep 0.2; done
curl -s -o /dev/null "$B/" || { echo "app.js ne démarre pas (le contrôle le lance sur le port 3049) :"; tail -5 "$LOG"; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' "$B/")" = 200 ] || { echo "GET / doit répondre 200."; exit 1; }
curl -s "$B/" | grep -q '<h1>Emprunts de la bibliothèque</h1>' || { echo "GET / doit répondre <h1>Emprunts de la bibliothèque</h1>."; exit 1; }
curl -s -D - -o /dev/null "$B/" | grep -qi '^x-powered-by: express' || { echo "app.js n'est pas une application Express."; exit 1; }
echo "Le site Express répond : <h1>Emprunts de la bibliothèque</h1> sur /."
```

````solution
`app.js` :

```javascript
import express from "express";

const PORT = Number(process.env.PORT ?? 3044);
const app = express();

app.get("/", (req, res) => {
  res.send("<h1>Emprunts de la bibliothèque</h1>");
});

app.listen(PORT, () => {
  console.log(`Site prêt : http://localhost:${PORT}`);
});
```

Le fichier complet, écrit par une commande :

```bash
cat > ~/byte-layers/node/express-web/app.js <<'EOF'
import express from "express";

const PORT = Number(process.env.PORT ?? 3044);
const app = express();

app.get("/", (req, res) => {
  res.send("<h1>Emprunts de la bibliothèque</h1>");
});

app.listen(PORT, () => {
  console.log(`Site prêt : http://localhost:${PORT}`);
});
EOF
```
````

## 01.3 - Ce qu'Express ajoute à la réponse

<!-- goal: observe -->

Observez la réponse entière de votre route, puis celle d'une adresse que vous n'avez pas déclarée :

```bash
curl -i http://localhost:3044/; echo; curl -i http://localhost:3044/nulle-part
```

Vous n'avez écrit qu'un `res.send(…)`. Express a ajouté le reste : `Content-Type: text/html; charset=utf-8`, déduit du texte envoyé, `Content-Length`, un `ETag` qui permet au navigateur de ne pas retélécharger une page inchangée, et `X-Powered-By: Express`. Pour `/nulle-part`, vous n'avez rien écrit du tout : Express répond seul `404 Not Found` avec une petite page `Cannot GET /nulle-part`. Avec le seul module `node:http`, chacune de ces lignes serait à écrire ; l'étape 05 en fait le bilan.

> ⚖️ **`X-Powered-By` en production.** Cet en-tête annonce à tout le monde le framework du site, ce qui aide un attaquant à cibler ses failles connues. On le retire en production avec `app.disable("x-powered-by")`. Le lab le garde : les contrôles s'en servent pour reconnaître votre site.

```acknowledge
J'ai lu les en-têtes ajoutés par Express
```
