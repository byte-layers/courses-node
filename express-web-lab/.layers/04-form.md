---
title: "04 - Le formulaire d'ajout"
description: "Afficher un formulaire de nouvel emprunt, lire ses champs avec express.urlencoded, refuser un formulaire incomplet en le réaffichant avec son message (400), enregistrer un formulaire complet, puis rediriger vers la liste. Voir le 302 dans l'onglet Réseau, et ce que fait F5 sans la redirection."
---

La bibliothécaire veut ajouter un emprunt depuis le site : un bouton « Nouvel emprunt » sur la liste, un **formulaire** à trois champs, et l'emprunt qui apparaît dans la liste dès l'envoi. Un formulaire HTML envoie ses champs dans le corps d'une requête `POST`, au format `livre=Kindred&lecteur=Amina&retour=2026-12-20` : il faut un middleware pour le lire, une **validation** pour refuser ce qui manque, et une **redirection** après l'enregistrement.

| Ce que reçoit le site | Ce qu'il répond |
|---|---|
| `GET /emprunts/nouveau` | la page du formulaire |
| `POST /emprunts` avec les trois champs remplis | l'emprunt est enregistré ; `302 Found` avec `Location: /emprunts` |
| `POST /emprunts` avec un champ vide | `400 Bad Request` : le formulaire réaffiché, avec « Les trois champs sont obligatoires. » et les valeurs déjà saisies |

La section 04.1 est du **support** (la vue du formulaire) ; vous écrivez les routes en 04.2 ; 04.3 observe la redirection.

## 04.1 - La vue du formulaire

Le formulaire est du HTML ordinaire ; il vous est donné. Il attend deux données de la route : `erreur` (un message, ou `null`) et `valeurs` (les champs déjà saisis, pour ne pas les perdre quand le formulaire revient avec une erreur).

```exec
cat > ~/byte-layers/node/express-web/views/nouveau.ejs <<'EOF'
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Nouvel emprunt</title>
  <link rel="stylesheet" href="/style.css">
</head>
<body>
  <h1>Nouvel emprunt</h1>
  <% if (erreur) { %>
    <p class="erreur"><%= erreur %></p>
  <% } %>
  <form method="post" action="/emprunts">
    <label>Livre <input name="livre" value="<%= valeurs.livre ?? '' %>"></label>
    <label>Lecteur <input name="lecteur" value="<%= valeurs.lecteur ?? '' %>"></label>
    <label>Retour prévu <input name="retour" type="date" value="<%= valeurs.retour ?? '' %>"></label>
    <button>Enregistrer</button>
  </form>
  <p><a href="/emprunts">Retour à la liste</a></p>
</body>
</html>
EOF
```

Trois choses à lire dans ce formulaire : `method="post"` et `action="/emprunts"` disent où il part ; l'attribut **`name`** de chaque champ devient le nom de la donnée envoyée (`livre`, `lecteur`, `retour`) ; et aucun champ n'a l'attribut `required`, exprès : le navigateur bloquerait alors l'envoi d'un champ vide, et vous ne verriez jamais la validation du serveur. Un client peut toujours envoyer ce qu'il veut, `curl` le premier : la validation côté serveur est la seule qui compte.

## 04.2 - Afficher, valider, enregistrer, rediriger

<!-- goal: implement -->

🚧 **À écrire** : dans `app.js`, et une ligne dans la vue de la liste.

1. Le corps d'un formulaire n'est lu que par un middleware : ajoutez **`express.urlencoded`** après `express.static`. Il range les champs dans **`req.body`** ; sans lui, `req.body` vaut `undefined`.
2. **`GET /emprunts/nouveau`** rend la vue `nouveau`, sans erreur ni valeur saisie : la vue lit `erreur` (un message, ou `null`) et `valeurs` (les champs déjà remplis).
3. **`POST /emprunts`** enregistre l'emprunt reçu avec `ajouter` (à importer), puis **redirige** vers `/emprunts` (**`res.redirect`**). S'il manque un des trois champs (une chaîne vide compte comme manquant), rien n'est enregistré : le formulaire revient avec le statut **400** (**`res.status`**), le message `Les trois champs sont obligatoires.` et les valeurs déjà saisies.
4. Dans `views/emprunts.ejs`, sous le compte des emprunts, un lien `Nouvel emprunt` vers `/emprunts/nouveau`, avec la classe `bouton`.

📖 [express.urlencoded](https://expressjs.com/en/5x/api/express/#expressurlencoded) · [req.body](https://expressjs.com/en/5x/api/request/#reqbody) · [res.status](https://expressjs.com/en/5x/api/response/#resstatus) · [res.redirect](https://expressjs.com/en/5x/api/response/#resredirect) · [Envoyer un formulaire (MDN)](https://developer.mozilla.org/fr/docs/Learn_web_development/Extensions/Forms/Sending_and_retrieving_form_data).

```hint
Le middleware : `app.use(express.urlencoded());`. La réponse d'erreur : `res.status(400).render("nouveau", { erreur: "…", valeurs: req.body })`. Dans la route : `const { livre, lecteur, retour } = req.body;` puis `if (!livre || !lecteur || !retour) { res.status(400).render(…); return; }`. Le `return` compte : sans lui, la fonction continuerait et enverrait une seconde réponse, et Express lèverait `ERR_HTTP_HEADERS_SENT`.
```

Le contrôle envoie un formulaire incomplet, puis un formulaire complet, comme le ferait le navigateur ; il retire ensuite l'emprunt de test.

```verify
cd ~/byte-layers/node/express-web 2>/dev/null || { echo "Le dossier ~/byte-layers/node/express-web n'existe pas : reprenez l'étape 01."; exit 1; }
LOG=$(mktemp)
PORT=3049 node app.js > "$LOG" 2>&1 &
PID=$!
D=~/byte-layers/node/express-web
nettoyer() { cd "$D" && node --input-type=module -e '
import { existsSync, readFileSync, writeFileSync } from "node:fs";
if (existsSync("emprunts.db")) { const { DatabaseSync } = await import("node:sqlite"); new DatabaseSync("emprunts.db").prepare("DELETE FROM emprunts WHERE lecteur = ?").run("Contrôle du lab"); }
if (existsSync("data/emprunts.json")) { const l = JSON.parse(readFileSync("data/emprunts.json", "utf8")); writeFileSync("data/emprunts.json", JSON.stringify(l.filter((e) => e.lecteur !== "Contrôle du lab"), null, 2) + "\n"); }' 2>/dev/null; }
trap 'kill $PID 2>/dev/null; nettoyer' EXIT
B=http://localhost:3049
for i in $(seq 1 25); do curl -s -o /dev/null "$B/" && break; sleep 0.2; done
curl -s -o /dev/null "$B/" || { echo "app.js ne démarre pas (le contrôle le lance sur le port 3049) :"; tail -5 "$LOG"; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' "$B/emprunts/nouveau")" = 200 ] || { echo "GET /emprunts/nouveau doit afficher le formulaire (200)."; exit 1; }
curl -s "$B/emprunts/nouveau" | grep -q 'action="/emprunts"' || { echo "GET /emprunts/nouveau doit rendre la vue nouveau.ejs."; exit 1; }
curl -s "$B/emprunts" | grep -q 'href="/emprunts/nouveau"' || { echo "La liste doit avoir un lien vers /emprunts/nouveau."; exit 1; }
avant=$(curl -s "$B/emprunts.json" | node -p 'JSON.parse(require("fs").readFileSync(0, "utf8")).length')
r=$(curl -s -w '\n%{http_code}' --data-urlencode 'livre=' --data-urlencode 'lecteur=Contrôle du lab' --data-urlencode 'retour=2026-12-31' "$B/emprunts")
[ "${r##*$'\n'}" = 400 ] || { echo "Un formulaire sans livre doit être refusé avec 400 (reçu : ${r##*$'\n'}). req.body est-il rempli (express.urlencoded) ?"; exit 1; }
echo "$r" | grep -q 'Les trois champs sont obligatoires.' || { echo "Le formulaire refusé doit revenir avec le message « Les trois champs sont obligatoires. »."; exit 1; }
echo "$r" | grep -q 'value="Contrôle du lab"' || { echo "Le formulaire refusé doit garder les valeurs déjà saisies (valeurs: req.body)."; exit 1; }
[ "$(curl -s "$B/emprunts.json" | node -p 'JSON.parse(require("fs").readFileSync(0, "utf8")).length')" = "$avant" ] || { echo "Un formulaire refusé ne doit rien enregistrer."; exit 1; }
h=$(curl -s -o /dev/null -D - --data-urlencode 'livre=Kindred' --data-urlencode 'lecteur=Contrôle du lab' --data-urlencode 'retour=2026-12-31' "$B/emprunts")
echo "$h" | head -1 | grep -q ' 302' || { echo "Un formulaire complet doit répondre par une redirection 302 (res.redirect), pas par une page."; exit 1; }
echo "$h" | grep -qi '^location: /emprunts' || { echo "La redirection doit mener à /emprunts."; exit 1; }
curl -s "$B/emprunts.json" | grep -q '"lecteur":"Contrôle du lab"' || { echo "L'emprunt envoyé doit être enregistré et apparaître dans /emprunts.json."; exit 1; }
echo "Le formulaire refuse un champ vide (400), enregistre un emprunt complet, puis redirige vers /emprunts (302)."
```

````solution
`app.js`, les parties qui changent :

```javascript
import { lister, ajouter } from "./stockage.js";
// …
app.use(express.static(join(import.meta.dirname, "public")));
app.use(express.urlencoded());
// …
app.get("/emprunts/nouveau", (req, res) => {
  res.render("nouveau", { erreur: null, valeurs: {} });
});

app.post("/emprunts", async (req, res) => {
  const { livre, lecteur, retour } = req.body;
  if (!livre || !lecteur || !retour) {
    res.status(400).render("nouveau", { erreur: "Les trois champs sont obligatoires.", valeurs: req.body });
    return;
  }
  await ajouter({ livre, lecteur, retour });
  res.redirect("/emprunts");
});
```

`views/emprunts.ejs`, sous le compte :

```html
  <p><%= emprunts.length %> emprunt(s)</p>
  <p><a class="bouton" href="/emprunts/nouveau">Nouvel emprunt</a></p>
```

Les fichiers complets, écrits par une commande :

```bash
cat > ~/byte-layers/node/express-web/app.js <<'EOF'
import express from "express";
import { join } from "node:path";
import { lister, ajouter } from "./stockage.js";

const PORT = Number(process.env.PORT ?? 3044);
const app = express();

app.set("view engine", "ejs");
app.set("views", join(import.meta.dirname, "views"));
app.use(express.static(join(import.meta.dirname, "public")));
app.use(express.urlencoded());

app.get("/", (req, res) => {
  res.send("<h1>Emprunts de la bibliothèque</h1>");
});

app.get("/emprunts", async (req, res) => {
  const emprunts = await lister();
  res.render("emprunts", { emprunts });
});

app.get("/emprunts/nouveau", (req, res) => {
  res.render("nouveau", { erreur: null, valeurs: {} });
});

app.post("/emprunts", async (req, res) => {
  const { livre, lecteur, retour } = req.body;
  if (!livre || !lecteur || !retour) {
    res.status(400).render("nouveau", { erreur: "Les trois champs sont obligatoires.", valeurs: req.body });
    return;
  }
  await ajouter({ livre, lecteur, retour });
  res.redirect("/emprunts");
});

app.get("/emprunts.json", async (req, res) => {
  res.json(await lister());
});

app.listen(PORT, () => {
  console.log(`Site prêt : http://localhost:${PORT}`);
});
EOF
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
  <p><a class="bouton" href="/emprunts/nouveau">Nouvel emprunt</a></p>
</body>
</html>
EOF
```
````

## 04.3 - La redirection après le POST

<!-- goal: run, observe -->

Ouvrez `http://localhost:3044/emprunts`, cliquez **Nouvel emprunt**, et envoyez d'abord le formulaire avec seulement un lecteur, puis remplissez-le en entier (par exemple Kindred, Amina, une date de décembre) et envoyez-le, l'onglet **Réseau** des outils de développement ouvert.

```gallery
- src: assets/express-form.png
  caption: "Le formulaire, sur /emprunts/nouveau"
- src: assets/express-form-error.png
  caption: "Envoyé sans livre ni date : le formulaire revient, avec son message et le lecteur déjà saisi"
- src: assets/express-after-post.png
  caption: "Envoyé complet : retour à la liste, avec Kindred en dernière ligne"
- src: assets/express-prg-list.png
  caption: "Onglet Réseau : le POST répond 302, le navigateur suit avec un GET /emprunts (200), puis style.css"
- src: assets/express-prg-network.png
  caption: "La ligne du POST : 302 Found et l'en-tête Location: /emprunts"
```

Trois requêtes pour un envoi : le `POST /emprunts`, qui enregistre et répond **302** avec **`Location: /emprunts`** ; le `GET /emprunts` que le navigateur fait seul en suivant cet en-tête ; puis la feuille de style. La dernière requête de l'onglet est un `GET` : appuyez sur F5, la liste se recharge, et rien n'est ajouté.

La même chose depuis le terminal : `curl` ne suit pas les redirections, il montre le 302 tel quel.

```bash
curl -i --data-urlencode "livre=La Horde du Contrevent" --data-urlencode "lecteur=Amina" --data-urlencode "retour=2026-12-22" http://localhost:3044/emprunts
```

`HTTP/1.1 302 Found`, `Location: /emprunts`, et un petit corps `Found. Redirecting to /emprunts`, prévu pour les clients qui ne suivraient pas l'en-tête. `--data-urlencode` encode chaque champ comme le ferait un navigateur, espaces compris.

> 🧪 **Expérience : F5 sans redirection.** Dans la route `POST /emprunts`, remplacez `res.redirect("/emprunts")` par `res.render("emprunts", { emprunts: await lister() })`, et enregistrez. Envoyez un emprunt depuis le formulaire : la liste s'affiche, mais c'est la réponse du `POST` ; l'onglet Réseau ne montre aucun `GET` après lui. Appuyez sur F5 : le navigateur demande s'il faut **renvoyer le formulaire** ; acceptez, et l'emprunt apparaît **deux fois**. Remettez le `res.redirect` : c'est le schéma **Post/Redirect/Get**, qui fait de chaque envoi un `POST` suivi d'un `GET`.

```acknowledge
J'ai vu le 302 et le GET qui le suit
```
