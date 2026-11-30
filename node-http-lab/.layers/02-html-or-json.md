---
title: "02 - La liste des livres, en HTML ou en JSON"
description: "Lire les livres dans un fichier JSON, les renvoyer en page HTML ou en JSON selon la route (/livres, /livres.json) et l'en-tête Accept, filtrer par auteur avec un paramètre de requête, et comparer les deux réponses dans l'onglet Réseau des DevTools."
---

La bibliothèque range ses livres dans un fichier JSON. Le serveur doit les montrer de deux façons : une **page HTML** pour un lecteur dans son navigateur, et du **JSON** pour un programme. Les mêmes données, deux **représentations** : c'est le client qui dit laquelle il veut, par la route qu'il demande ou par l'en-tête **`Accept`** de sa requête.

La section 02.1 est du **support** (les données, et deux fonctions fournies) ; en 02.2 et 02.3 vous écrivez les routes ; 02.4 compare les réponses dans le navigateur.

## 02.1 - Les livres et la page fournis

Le fichier des livres, quatre pour commencer :

```exec
mkdir -p ~/byte-layers/node/http/data && cat > ~/byte-layers/node/http/data/livres.json <<'EOF'
[
  { "titre": "Dune", "auteur": "Frank Herbert", "annee": 1965 },
  { "titre": "Fondation", "auteur": "Isaac Asimov", "annee": 1951 },
  { "titre": "Les Robots", "auteur": "Isaac Asimov", "annee": 1950 },
  { "titre": "La Main gauche de la nuit", "auteur": "Ursula K. Le Guin", "annee": 1969 }
]
EOF
```

Construire une page HTML en JavaScript, c'est assembler du texte. Copiez ces deux fonctions dans `server.js`, entre la ligne `const PORT = Number(process.env.PORT ?? 3043);` et `createServer`. `pageLivres`, donnée, reçoit un tableau de livres et rend la page entière. `echapper`, que vous écrirez en 02.2, doit remplacer les caractères qui ont un sens en HTML (`<`, `>`, `&`, `"`) : sans elle, un titre qui contiendrait `<script>` deviendrait du code exécuté dans la page de chaque lecteur.

```javascript
// Remplace les caractères qui ont un sens en HTML
function echapper(texte) {
  // TODO : rendre String(texte), avec & < > " remplacés
  //   par &amp; &lt; &gt; &quot; (la méthode replaceAll des chaînes)
}

function pageLivres(livres) {
  const lignes = livres
    .map((l) => `<tr><td>${echapper(l.titre)}</td><td>${echapper(l.auteur)}</td><td>${l.annee}</td></tr>`)
    .join("\n");
  return `<!DOCTYPE html>
<html lang="fr">
<head><meta charset="utf-8"><title>Livres</title></head>
<body>
<h1>Livres</h1>
<table>
<tr><th>Titre</th><th>Auteur</th><th>Année</th></tr>
${lignes}
</table>
</body>
</html>`;
}
```

Un moteur de gabarits (EJS, Handlebars…) ferait ce travail, échappement compris. Avec `node:http` seul, il n'y en a pas : c'est à vous.

## 02.2 - La route /livres, en HTML ou en JSON

<!-- goal: implement, observe -->

`req.url` contient le chemin **et** les paramètres (`/livres?auteur=asimov`). Pour comparer le chemin seul, découpez l'adresse avec **`new URL`**, qui exige une adresse complète : on lui donne `req.url` et une base faite de l'en-tête `Host`.

🚧 **À écrire** : dans `server.js`, cinq changements.

1. En tête du fichier, importez `readFile` de `node:fs/promises` et `join` de `node:path`, puis déclarez, sous `PORT`, le chemin du fichier : `const DONNEES = join(import.meta.dirname, "data", "livres.json");`. **`import.meta.dirname`** est le dossier du fichier `server.js` lui-même : le chemin reste juste quel que soit le dossier d'où l'on lance `node`.
2. Rendez la fonction de `createServer` **`async`** (`async (req, res) => { … }`), pour pouvoir y attendre `readFile`, et créez l'adresse découpée juste après le `console.log` : `const url = new URL(req.url, \`http://${req.headers.host}\`);`. La condition de `/` compare désormais `url.pathname`.
3. Ajoutez une branche avant le 404 : `GET` sur `/livres` **ou** `/livres.json`. Elle lit le fichier (`JSON.parse(await readFile(DONNEES, "utf8"))`), puis décide : JSON si le chemin est `/livres.json`, ou si l'en-tête **`req.headers.accept`** contient `application/json` ; la page `pageLivres(livres)` sinon.
4. Le JSON part avec `Content-Type: application/json; charset=utf-8` et `JSON.stringify(livres)` ; la page avec `text/html; charset=utf-8`.
5. Écrivez le corps d'**`echapper`** : elle rend le texte reçu avec `&`, `<`, `>` et `"` remplacés par `&amp;`, `&lt;`, `&gt;` et `&quot;`. L'ordre des remplacements compte : à vous de trouver lequel passe en premier.

📖 [La classe URL](https://nodejs.org/docs/latest-v24.x/api/url.html#class-url) · [message.headers](https://nodejs.org/docs/latest-v24.x/api/http.html#messageheaders) · [import.meta.dirname](https://nodejs.org/docs/latest-v24.x/api/esm.html#importmetadirname) · [L'en-tête Accept (MDN)](https://developer.mozilla.org/fr/docs/Web/HTTP/Reference/Headers/Accept).

```hint
Pour `echapper`, essayez le titre `<b>` : si `&` est remplacé en dernier, `&lt;` devient `&amp;lt;`, et la page affiche `&lt;b&gt;` au lieu de `<b>`. L'en-tête `Accept` peut manquer (curl sans `-H` envoie `Accept: */*`, un autre client rien du tout) : `(req.headers.accept ?? "").includes("application/json")` ne plante jamais. Calculez un booléen `veutJson`, puis un `if (veutJson) { … } else { … }` avec un `writeHead` et un `end` dans chaque branche.
```

Le contrôle demande la liste trois fois : `/livres` sans préférence, `/livres` avec `Accept: application/json`, puis `/livres.json`.

```verify
cd ~/byte-layers/node/http 2>/dev/null || { echo "Le dossier ~/byte-layers/node/http n'existe pas : reprenez l'étape 01."; exit 1; }
LOG=$(mktemp)
PORT=3049 node server.js > "$LOG" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null' EXIT
B=http://localhost:3049
for i in $(seq 1 25); do curl -s -o /dev/null "$B/" && break; sleep 0.2; done
curl -s -o /dev/null "$B/" || { echo "server.js ne démarre pas (le contrôle le lance sur le port 3049) :"; tail -5 "$LOG"; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' "$B/livres")" = 200 ] || { echo "GET /livres doit répondre 200 : lisez le terminal du serveur, une erreur s'y affiche peut-être."; exit 1; }
curl -s -o /dev/null -w '%{content_type}' "$B/livres" | grep -q '^text/html' || { echo "Sans Accept: application/json, /livres doit renvoyer la page HTML (Content-Type: text/html)."; exit 1; }
curl -s "$B/livres" | grep -q '<td>Fondation</td>' || { echo "La page de /livres doit contenir une ligne par livre (<td>Fondation</td>…)."; exit 1; }
curl -s -o /dev/null -w '%{content_type}' -H 'Accept: application/json' "$B/livres" | grep -q '^application/json' || { echo "Avec Accept: application/json, /livres doit renvoyer du JSON (Content-Type: application/json)."; exit 1; }
curl -s -H 'Accept: application/json' "$B/livres" | node -e 'const l = JSON.parse(require("fs").readFileSync(0, "utf8")); process.exit(Array.isArray(l) && l.length >= 4 && l.some((x) => x.titre === "Dune") ? 0 : 1)' || { echo "Le JSON de /livres doit être le tableau des livres du fichier."; exit 1; }
curl -s -o /dev/null -w '%{content_type}' "$B/livres.json" | grep -q '^application/json' || { echo "/livres.json doit toujours renvoyer du JSON, quel que soit l'en-tête Accept."; exit 1; }
F=data/livres.json; SAUVE=$(mktemp); cp "$F" "$SAUVE"; trap 'kill $PID 2>/dev/null; cp "$SAUVE" "$F"' EXIT
node -e 'const f = "data/livres.json"; const l = JSON.parse(require("fs").readFileSync(f, "utf8")); l.push({ titre: "<b>Piège</b> & \"co\"", auteur: "Contrôle", annee: 2026 }); require("fs").writeFileSync(f, JSON.stringify(l))'
curl -s "$B/livres" | grep -qF '&lt;b&gt;Piège&lt;/b&gt; &amp; &quot;co&quot;' || { echo "Le titre <b>Piège</b> & \"co\" doit s'afficher échappé : &lt;b&gt;Piège&lt;/b&gt; &amp; &quot;co&quot;. Vérifiez echapper, et l'ordre de ses remplacements."; exit 1; }
echo "/livres répond en HTML ou en JSON selon Accept, /livres.json toujours en JSON, et la page échappe les titres."
```

````solution
`server.js`, les parties qui changent :

```javascript
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { join } from "node:path";

const PORT = Number(process.env.PORT ?? 3043);
const DONNEES = join(import.meta.dirname, "data", "livres.json");

// Remplace les caractères qui ont un sens en HTML
function echapper(texte) {
  return String(texte)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}
// …
const server = createServer(async (req, res) => {
  console.log(req.method, req.url);
  const url = new URL(req.url, `http://${req.headers.host}`);

  if (req.method === "GET" && url.pathname === "/") {
    // …
  } else if (req.method === "GET" && (url.pathname === "/livres" || url.pathname === "/livres.json")) {
    let livres = JSON.parse(await readFile(DONNEES, "utf8"));
    // …
    const veutJson = url.pathname === "/livres.json" || (req.headers.accept ?? "").includes("application/json");
    if (veutJson) {
      res.writeHead(200, { "Content-Type": "application/json; charset=utf-8" });
      res.end(JSON.stringify(livres));
    } else {
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
      res.end(pageLivres(livres));
    }
  } else {
```

Le fichier complet, écrit par une commande :

```bash
cat > ~/byte-layers/node/http/server.js <<'EOF'
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { join } from "node:path";

const PORT = Number(process.env.PORT ?? 3043);
const DONNEES = join(import.meta.dirname, "data", "livres.json");

// Remplace les caractères qui ont un sens en HTML
function echapper(texte) {
  return String(texte)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function pageLivres(livres) {
  const lignes = livres
    .map((l) => `<tr><td>${echapper(l.titre)}</td><td>${echapper(l.auteur)}</td><td>${l.annee}</td></tr>`)
    .join("\n");
  return `<!DOCTYPE html>
<html lang="fr">
<head><meta charset="utf-8"><title>Livres</title></head>
<body>
<h1>Livres</h1>
<table>
<tr><th>Titre</th><th>Auteur</th><th>Année</th></tr>
${lignes}
</table>
</body>
</html>`;
}

const server = createServer(async (req, res) => {
  console.log(req.method, req.url);
  const url = new URL(req.url, `http://${req.headers.host}`);

  if (req.method === "GET" && url.pathname === "/") {
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
    res.end("<!DOCTYPE html><title>Bibliothèque</title><h1>Bibliothèque</h1>");
  } else if (req.method === "GET" && (url.pathname === "/livres" || url.pathname === "/livres.json")) {
    let livres = JSON.parse(await readFile(DONNEES, "utf8"));
    const veutJson = url.pathname === "/livres.json" || (req.headers.accept ?? "").includes("application/json");
    if (veutJson) {
      res.writeHead(200, { "Content-Type": "application/json; charset=utf-8" });
      res.end(JSON.stringify(livres));
    } else {
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
      res.end(pageLivres(livres));
    }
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

Observez la négociation vous-même, sur votre serveur du port 3043 : la même adresse, demandée sans puis avec l'en-tête `Accept: application/json`.

```bash
curl -s http://localhost:3043/livres | head -5; echo ---; curl -s -H "Accept: application/json" http://localhost:3043/livres; echo
```

La première réponse commence par `<!DOCTYPE html>`, la seconde est le tableau en JSON : même adresse, deux représentations. Dans le terminal du serveur, les deux requêtes s'écrivent pareil, `GET /livres` : seul l'en-tête les distingue.
## 02.3 - Filtrer par auteur

<!-- goal: implement -->

Un lecteur veut les livres d'Isaac Asimov : `/livres?auteur=asimov`. Le paramètre est déjà découpé par `new URL`.

🚧 **À écrire** : dans la branche des livres de `server.js`, juste après la lecture du fichier, lisez le paramètre avec **`url.searchParams.get("auteur")`**. S'il est présent, ne gardez que les livres dont l'auteur le **contient**, sans tenir compte des majuscules (`asimov` trouve `Isaac Asimov`). Sans paramètre, `get` rend `null` : la liste reste entière. Le filtre vaut pour les deux représentations, puisqu'il passe avant le choix HTML ou JSON.

📖 [url.searchParams](https://nodejs.org/docs/latest-v24.x/api/url.html#urlsearchparams) · [URLSearchParams.get](https://nodejs.org/docs/latest-v24.x/api/url.html#urlsearchparamsgetname).

```hint
`livres = livres.filter((l) => l.auteur.toLowerCase().includes(auteur.toLowerCase()));` dans un `if (auteur) { … }`. `livres` doit donc être déclaré avec `let`.
```

```verify
cd ~/byte-layers/node/http 2>/dev/null || { echo "Le dossier ~/byte-layers/node/http n'existe pas : reprenez l'étape 01."; exit 1; }
LOG=$(mktemp)
PORT=3049 node server.js > "$LOG" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null' EXIT
B=http://localhost:3049
for i in $(seq 1 25); do curl -s -o /dev/null "$B/" && break; sleep 0.2; done
curl -s -o /dev/null "$B/" || { echo "server.js ne démarre pas (le contrôle le lance sur le port 3049) :"; tail -5 "$LOG"; exit 1; }
n() { curl -s "$B/livres.json$1" | node -e 'try { console.log(JSON.parse(require("fs").readFileSync(0, "utf8")).length) } catch { console.log("x") }'; }
[ "$(n '?auteur=asimov')" = 2 ] || { echo "/livres.json?auteur=asimov doit renvoyer les 2 livres d'Isaac Asimov (reçu : $(n '?auteur=asimov'))."; exit 1; }
[ "$(n '?auteur=ASIMOV')" = 2 ] || { echo "Le filtre ne doit pas tenir compte des majuscules : ?auteur=ASIMOV doit aussi trouver 2 livres."; exit 1; }
[ "$(n '?auteur=personne')" = 0 ] || { echo "Un auteur absent doit donner un tableau vide, []."; exit 1; }
[ "$(n '')" -ge 4 ] 2>/dev/null || { echo "Sans paramètre, la liste doit rester entière."; exit 1; }
curl -s "$B/livres?auteur=herbert" | grep -q '<td>Dune</td>' && ! curl -s "$B/livres?auteur=herbert" | grep -q '<td>Fondation</td>' || { echo "Le filtre doit valoir aussi pour la page HTML : /livres?auteur=herbert ne montre que Dune."; exit 1; }
echo "Le filtre par auteur marche, en HTML comme en JSON."
```

````solution
`server.js`, dans la branche des livres :

```javascript
    let livres = JSON.parse(await readFile(DONNEES, "utf8"));
    const auteur = url.searchParams.get("auteur");
    if (auteur) {
      livres = livres.filter((l) => l.auteur.toLowerCase().includes(auteur.toLowerCase()));
    }
```

Le fichier complet, écrit par une commande :

```bash
cat > ~/byte-layers/node/http/server.js <<'EOF'
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { join } from "node:path";

const PORT = Number(process.env.PORT ?? 3043);
const DONNEES = join(import.meta.dirname, "data", "livres.json");

// Remplace les caractères qui ont un sens en HTML
function echapper(texte) {
  return String(texte)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function pageLivres(livres) {
  const lignes = livres
    .map((l) => `<tr><td>${echapper(l.titre)}</td><td>${echapper(l.auteur)}</td><td>${l.annee}</td></tr>`)
    .join("\n");
  return `<!DOCTYPE html>
<html lang="fr">
<head><meta charset="utf-8"><title>Livres</title></head>
<body>
<h1>Livres</h1>
<table>
<tr><th>Titre</th><th>Auteur</th><th>Année</th></tr>
${lignes}
</table>
</body>
</html>`;
}

const server = createServer(async (req, res) => {
  console.log(req.method, req.url);
  const url = new URL(req.url, `http://${req.headers.host}`);

  if (req.method === "GET" && url.pathname === "/") {
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
    res.end("<!DOCTYPE html><title>Bibliothèque</title><h1>Bibliothèque</h1>");
  } else if (req.method === "GET" && (url.pathname === "/livres" || url.pathname === "/livres.json")) {
    let livres = JSON.parse(await readFile(DONNEES, "utf8"));
    const auteur = url.searchParams.get("auteur");
    if (auteur) {
      livres = livres.filter((l) => l.auteur.toLowerCase().includes(auteur.toLowerCase()));
    }
    const veutJson = url.pathname === "/livres.json" || (req.headers.accept ?? "").includes("application/json");
    if (veutJson) {
      res.writeHead(200, { "Content-Type": "application/json; charset=utf-8" });
      res.end(JSON.stringify(livres));
    } else {
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
      res.end(pageLivres(livres));
    }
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

## 02.4 - Comparer les deux réponses dans le navigateur

<!-- goal: observe -->

Ouvrez `http://localhost:3043/livres` dans le navigateur, puis les **outils de développement** (F12, ou Cmd+Option+I sur macOS), onglet **Réseau** (*Network*), et rechargez la page. Cliquez la ligne `livres`, puis l'onglet **En-têtes** (*Headers*). Faites de même avec `http://localhost:3043/livres.json`.

```gallery
- src: assets/http-livres-page.png
  caption: "/livres dans le navigateur : la page HTML, un tableau sans style"
- src: assets/http-livres-network.png
  caption: "Onglet Réseau, /livres : Content-Type text/html ; en bas, l'en-tête Accept du navigateur"
- src: assets/http-livres-json-page.png
  caption: "/livres.json dans le navigateur : le JSON affiché tel quel"
- src: assets/http-livres-json-network.png
  caption: "Onglet Réseau, /livres.json : même statut, Content-Type application/json"
```

Lisez l'en-tête **`Accept`** que le navigateur envoie, en bas des deux captures : `text/html,application/xhtml+xml,…,*/*;q=0.8`. Il n'y figure pas `application/json` : c'est pourquoi `/livres` lui renvoie la page. Un navigateur ne sait pas envoyer un autre `Accept` en tapant une adresse, d'où l'intérêt de `/livres.json`, une adresse qui ne dépend pas de l'en-tête. Un programme, lui, choisit son en-tête, comme `curl -H` l'a fait en 02.2.

```acknowledge
J'ai lu l'en-tête Accept du navigateur
```
