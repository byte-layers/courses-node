---
title: "03 - La liste en HTML et en JSON, côte à côte"
description: "Brancher EJS et express.static, écrire la vue de la liste, puis deux routes qui lisent les mêmes emprunts : /emprunts rend une page, /emprunts.json du JSON. Comparer les deux réponses dans l'onglet Réseau des DevTools."
---

La liste des emprunts a deux lecteurs : une personne, qui veut une **page** lisible dans son navigateur, et un programme, qui veut du **JSON**. Les deux routes de cette étape lisent les mêmes données, avec la même fonction `lister()`, et ne diffèrent que par leur dernière ligne : **`res.render`** pour la page, **`res.json`** pour les données.

La section 03.1 est du **support** (la feuille de style et le squelette de la vue) ; vous écrivez la vue en 03.2 et les routes en 03.3 ; 03.4 compare les réponses.

## 03.1 - La feuille de style et le squelette de la vue

Le site sert ses fichiers statiques depuis le dossier `public`, et ses vues EJS depuis le dossier `views`. Le bloc suivant écrit la feuille de style du site, puis la vue de la liste, `emprunts.ejs`, dont la boucle reste à écrire :

```exec
cd ~/byte-layers/node/express-web && mkdir -p public views && cat > public/style.css <<'EOF'
body { font-family: system-ui, sans-serif; max-width: 44rem; margin: 2rem auto; padding: 0 1rem; color: #1e293b; }
table { width: 100%; border-collapse: collapse; margin: 1rem 0; }
th, td { border-bottom: 1px solid #cbd5e1; padding: 0.45rem; text-align: left; }
form { display: grid; gap: 0.75rem; max-width: 24rem; }
label { display: grid; gap: 0.25rem; }
.erreur { color: #b91c1c; }
a.bouton, button { background: #4f46e5; color: white; border: 0; border-radius: 6px; padding: 0.5rem 0.9rem; text-decoration: none; font: inherit; cursor: pointer; }
EOF
cat > views/emprunts.ejs <<'EOF'
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Emprunts</title>
  <link rel="stylesheet" href="/style.css">
</head>
<body>
  <h1>Emprunts en cours</h1>
  <table>
    <tr><th>Livre</th><th>Lecteur</th><th>Retour prévu</th></tr>
    <%# TODO : une ligne <tr> par emprunt, avec le livre, le lecteur et la date de retour %>
  </table>
  <%# TODO : le nombre d'emprunts, par exemple « 3 emprunt(s) » %>
</body>
</html>
EOF
```

La feuille de style prévoit déjà le formulaire et le bouton des étapes suivantes. Dans la vue, `<%# … %>` est un **commentaire EJS** : il n'apparaît pas dans la page envoyée.

## 03.2 - La vue de la liste

<!-- goal: implement -->

Une vue EJS est une page HTML où s'insèrent des morceaux de JavaScript. La route lui passera un objet `{ emprunts }` : dans la vue, `emprunts` est le tableau.

🚧 **À écrire** : dans `views/emprunts.ejs`, remplacez les deux `TODO`. Une boucle **`<% for (const e of emprunts) { %>`** … **`<% } %>`** répète une ligne `<tr>` ; dans cette ligne, **`<%= e.livre %>`** affiche une valeur, échappée (un `<` devient `&lt;`). Sous le tableau, affichez `emprunts.length` suivi de `emprunt(s)` dans un paragraphe.

📖 [Les balises EJS](https://ejs.co/docs/#tags) · [Les moteurs de vues dans Express](https://expressjs.com/en/guide/using-template-engines.html).

```hint
Les balises `<% %>` exécutent du JavaScript sans rien afficher : elles ouvrent et ferment la boucle. Les balises `<%= %>` affichent. Une ligne : `<tr><td><%= e.livre %></td><td>…</td><td>…</td></tr>`.
```

Le contrôle remplit votre vue avec deux emprunts de test, dont un titre piégé, sans passer par le site :

```verify
D=~/byte-layers/node/express-web; cd "$D" || exit 1
[ -f views/emprunts.ejs ] || { echo "Pas de views/emprunts.ejs : relancez le bloc de 03.1."; exit 1; }
node --input-type=module -e '
import ejs from "ejs";
const fail = (m) => { console.log(m); process.exit(1); };
let html;
try { html = await ejs.renderFile("views/emprunts.ejs", { emprunts: [ { id: 1, livre: "Dune", lecteur: "Karim", retour: "2026-12-14" }, { id: 2, livre: "<b>Piège</b>", lecteur: "Léa", retour: "2026-12-03" } ] }); }
catch (e) { fail("La vue ne se compile pas : " + e.message.split("\n").slice(-1)[0]); }
if (html.includes("TODO")) fail("Il reste un TODO dans la vue.");
if (!/<td>\s*(<a [^>]*>)?\s*Dune\s*(<\/a>)?\s*<\/td>\s*<td>\s*Karim\s*<\/td>\s*<td>\s*2026-12-14\s*<\/td>/.test(html)) fail("Chaque emprunt doit donner une ligne <tr> avec trois cellules : livre, lecteur, retour.");
if (!html.includes("&lt;b&gt;Piège&lt;/b&gt;")) fail("Les valeurs doivent être affichées avec <%= %>, qui échappe le HTML.");
if (!/2\s+emprunt\(s\)/.test(html)) fail("Sous le tableau, la vue doit afficher le nombre d’emprunts : « 2 emprunt(s) ».");
console.log("La vue affiche une ligne par emprunt, échappée, et leur nombre.");
'
```

````solution
`views/emprunts.ejs`, le tableau et le compte :

```html
  <table>
    <tr><th>Livre</th><th>Lecteur</th><th>Retour prévu</th></tr>
    <% for (const e of emprunts) { %>
      <tr><td><%= e.livre %></td><td><%= e.lecteur %></td><td><%= e.retour %></td></tr>
    <% } %>
  </table>
  <p><%= emprunts.length %> emprunt(s)</p>
```

Le fichier complet, écrit par une commande :

```bash
cat > ~/byte-layers/node/express-web/views/emprunts.ejs <<'EOF'
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Emprunts</title>
  <link rel="stylesheet" href="/style.css">
</head>
<body>
  <h1>Emprunts en cours</h1>
  <table>
    <tr><th>Livre</th><th>Lecteur</th><th>Retour prévu</th></tr>
    <% for (const e of emprunts) { %>
      <tr><td><%= e.livre %></td><td><%= e.lecteur %></td><td><%= e.retour %></td></tr>
    <% } %>
  </table>
  <p><%= emprunts.length %> emprunt(s)</p>
</body>
</html>
EOF
```
````

## 03.3 - Les routes /emprunts et /emprunts.json

<!-- goal: implement, run -->

🚧 **À écrire** : dans `app.js`, quatre ajouts.

1. Importez `lister` de `./stockage.js`, et `join` de `node:path`.
2. Déclarez EJS comme moteur de vues et `views` comme dossier des vues, deux réglages de **`app.set`** (`view engine` et `views`), puis servez le dossier `public` avec le middleware **`express.static`**. Partez d'`import.meta.dirname` pour les deux chemins : ils restent justes quel que soit le dossier d'où l'on lance `node`.
3. **`GET /emprunts`** rend la vue `emprunts` remplie avec la liste de `lister()` (**`res.render`**).
4. **`GET /emprunts.json`** rend la même liste en JSON (**`res.json`**).

📖 [app.set](https://expressjs.com/en/5x/api/application/#appset) · [express.static](https://expressjs.com/en/5x/api/express/#expressstatic) · [res.render](https://expressjs.com/en/5x/api/response/#resrender) · [res.json](https://expressjs.com/en/5x/api/response/#resjson).

```hint
Les trois réglages : `app.set("view engine", "ejs")`, `app.set("views", join(import.meta.dirname, "views"))` et `app.use(express.static(join(import.meta.dirname, "public")))`. `res.render` prend le nom de la vue sans `.ejs` ni dossier : `"emprunts"` désigne `views/emprunts.ejs`. La route JSON tient en une ligne : `res.json(await lister());`.
```

`node --watch` redémarre votre site quand vous enregistrez `app.js`. Le contrôle lance sa copie, demande les deux adresses et compare leurs données :

```verify
cd ~/byte-layers/node/express-web 2>/dev/null || { echo "Le dossier ~/byte-layers/node/express-web n'existe pas : reprenez l'étape 01."; exit 1; }
LOG=$(mktemp)
PORT=3049 node app.js > "$LOG" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null' EXIT
B=http://localhost:3049
for i in $(seq 1 25); do curl -s -o /dev/null "$B/" && break; sleep 0.2; done
curl -s -o /dev/null "$B/" || { echo "app.js ne démarre pas (le contrôle le lance sur le port 3049) :"; tail -5 "$LOG"; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' "$B/emprunts")" = 200 ] || { echo "GET /emprunts doit répondre 200 : lisez le terminal du site, une erreur s'y affiche peut-être."; exit 1; }
curl -s -o /dev/null -w '%{content_type}' "$B/emprunts" | grep -q '^text/html' || { echo "/emprunts doit renvoyer une page HTML."; exit 1; }
curl -s "$B/emprunts" | grep -q 'Emprunts en cours' || { echo "/emprunts doit rendre la vue emprunts.ejs (titre « Emprunts en cours »)."; exit 1; }
curl -s -o /dev/null -w '%{content_type}' "$B/emprunts.json" | grep -q '^application/json' || { echo "/emprunts.json doit renvoyer du JSON (res.json)."; exit 1; }
curl -s "$B/emprunts.json" > /tmp/bl-ew-liste.json
node -e 'const l = JSON.parse(require("fs").readFileSync("/tmp/bl-ew-liste.json", "utf8")); process.exit(Array.isArray(l) && l.some((e) => e.livre === "Dune" && e.lecteur === "Karim") ? 0 : 1)' || { echo "/emprunts.json doit rendre le tableau des emprunts, avec Dune emprunté par Karim."; exit 1; }
n=$(node -p 'JSON.parse(require("fs").readFileSync("/tmp/bl-ew-liste.json", "utf8")).length')
curl -s "$B/emprunts" | grep -Eq "$n +emprunt\(s\)" || { echo "La page doit compter autant d'emprunts que le JSON ($n)."; exit 1; }
curl -s -o /dev/null -w '%{content_type}' "$B/style.css" | grep -q '^text/css' || { echo "/style.css doit être servi par express.static, en text/css."; exit 1; }
echo "/emprunts (HTML) et /emprunts.json (JSON) montrent les mêmes $n emprunts."
```

````solution
`app.js` :

```javascript
import express from "express";
import { join } from "node:path";
import { lister } from "./stockage.js";

const PORT = Number(process.env.PORT ?? 3044);
const app = express();

app.set("view engine", "ejs");
app.set("views", join(import.meta.dirname, "views"));
app.use(express.static(join(import.meta.dirname, "public")));

app.get("/", (req, res) => {
  res.send("<h1>Emprunts de la bibliothèque</h1>");
});

app.get("/emprunts", async (req, res) => {
  const emprunts = await lister();
  res.render("emprunts", { emprunts });
});

app.get("/emprunts.json", async (req, res) => {
  res.json(await lister());
});

app.listen(PORT, () => {
  console.log(`Site prêt : http://localhost:${PORT}`);
});
```

Le fichier complet, écrit par une commande :

```bash
cat > ~/byte-layers/node/express-web/app.js <<'EOF'
import express from "express";
import { join } from "node:path";
import { lister } from "./stockage.js";

const PORT = Number(process.env.PORT ?? 3044);
const app = express();

app.set("view engine", "ejs");
app.set("views", join(import.meta.dirname, "views"));
app.use(express.static(join(import.meta.dirname, "public")));

app.get("/", (req, res) => {
  res.send("<h1>Emprunts de la bibliothèque</h1>");
});

app.get("/emprunts", async (req, res) => {
  const emprunts = await lister();
  res.render("emprunts", { emprunts });
});

app.get("/emprunts.json", async (req, res) => {
  res.json(await lister());
});

app.listen(PORT, () => {
  console.log(`Site prêt : http://localhost:${PORT}`);
});
EOF
```
````

## 03.4 - Comparer les deux réponses dans le navigateur

<!-- goal: observe -->

Ouvrez `http://localhost:3044/emprunts`, puis `http://localhost:3044/emprunts.json`. Ouvrez les **outils de développement** (F12, ou Cmd+Option+I sur macOS), onglet **Réseau** (*Network*), rechargez chaque page, cliquez la première ligne puis l'onglet **En-têtes** (*Headers*).

```gallery
- src: assets/express-emprunts-page.png
  caption: "/emprunts : la vue EJS remplie, avec sa feuille de style"
- src: assets/express-emprunts-network.png
  caption: "Onglet Réseau, /emprunts : Content-Type text/html, puis la requête de style.css"
- src: assets/express-emprunts-json-page.png
  caption: "/emprunts.json : les mêmes emprunts, en JSON"
- src: assets/express-emprunts-json-network.png
  caption: "Onglet Réseau, /emprunts.json : Content-Type application/json, une seule requête"
```

Mêmes données, deux représentations : la page déclenche une seconde requête, `style.css`, que le navigateur a lue dans le `<link>` ; le JSON n'en déclenche aucune. Dans les deux réponses, Express a posé seul `Content-Type`, `Content-Length` et un `ETag`.

Rechargez ensuite `/emprunts` une seconde fois, sans rien changer : la ligne `emprunts` passe souvent en **`304 Not Modified`**. Le navigateur a renvoyé l'`ETag` reçu, Express a vu que la page n'avait pas changé, et a répondu sans corps. Cochez **Disable cache** (*Désactiver le cache*) en haut de l'onglet pour retrouver un `200` à chaque fois.

Observez enfin la même chose depuis le terminal : un programme qui lit `/emprunts.json` reçoit directement des données exploitables.

```bash
curl -s http://localhost:3044/emprunts.json | node -e 'for (const e of JSON.parse(require("fs").readFileSync(0, "utf8"))) console.log(`${e.livre} : retour le ${e.retour}`)'
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `curl -s http://localhost:3044/emprunts.json` | demande le JSON, sans la barre de progression (`-s`) |
> | `\|` | envoie ce que `curl` affiche à la commande suivante, au lieu de l'écran |
> | `node -e '…'` | exécute le petit programme entre guillemets |
> | `readFileSync(0, "utf8")` | lit l'entrée standard (le descripteur 0), donc ce que `curl` envoie |
> | `for (const e of JSON.parse(…)) console.log(…)` | décode le JSON et écrit une ligne par emprunt |

Trois lignes, `Dune : retour le 2026-12-14` en tête : c'est ce que fera, un jour, l'application de rappel.

```acknowledge
J'ai comparé les deux réponses
```
