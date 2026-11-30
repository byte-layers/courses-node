---
title: "03 - Enregistrer un livre"
description: "Recevoir un POST /livres : lire le corps par morceaux, le décoder en JSON, refuser ce qui ne va pas (400), écrire le livre dans le fichier, puis répondre 201 avec l'en-tête Location. Observer la requête et la réponse avec curl -i."
---

La bibliothèque veut ajouter des livres sans ouvrir le fichier à la main : un programme enverra un `POST /livres` avec le livre en JSON dans le **corps** de la requête, et le serveur l'écrira dans `data/livres.json`. Avec `node:http`, rien n'est fait pour vous : le corps arrive **par morceaux**, il peut ne pas être du JSON, ou ne pas avoir les bons champs. À chaque cas sa réponse.

| Ce que reçoit le serveur | Ce qu'il répond |
|---|---|
| un livre complet : `{"titre":"Kindred","auteur":"Octavia E. Butler","annee":1979}` | `201 Created`, l'en-tête `Location: /livres`, et le livre enregistré en JSON |
| un corps qui n'est pas du JSON | `400 Bad Request`, `{"erreur":"Le corps n'est pas du JSON"}` |
| du JSON sans titre, sans auteur, ou sans année entière | `400 Bad Request`, `{"erreur":"Il faut un titre, un auteur et une année"}` |

Dans les deux cas d'erreur, le fichier ne change pas.

## 03.1 - Recevoir le POST et enregistrer le livre

<!-- goal: implement -->

🚧 **À écrire** : dans `server.js`, ajoutez `writeFile` à l'import de `node:fs/promises`, puis une branche avant le 404, pour `POST` sur `/livres`. Dans cette branche :

1. Accumulez le corps : une variable `corps = ""`, à laquelle l'événement **`data`** de `req` ajoute chaque morceau.
2. À l'événement **`end`**, le corps est complet. Décodez-le avec `JSON.parse` dans un `try` : en cas d'erreur, répondez 400 et arrêtez-vous là avec `return`.
3. Vérifiez les champs : `titre` et `auteur` des chaînes (`typeof … === "string"`), `annee` un entier (`Number.isInteger`). Sinon, 400.
4. Relisez le fichier, ajoutez le livre (seulement ces trois champs, pas ce que le client aurait ajouté d'autre), et réécrivez-le avec **`writeFile`** et `JSON.stringify(livres, null, 2) + "\n"`, lisible par un humain.
5. Répondez **201** avec `Content-Type: application/json; charset=utf-8` et `Location: /livres`, et le livre enregistré en corps.

La fonction donnée à `req.on("end", …)` doit être `async` pour attendre `readFile` et `writeFile`.

📖 [http.IncomingMessage, un flux lisible](https://nodejs.org/docs/latest-v24.x/api/http.html#class-httpincomingmessage) · [L'événement data](https://nodejs.org/docs/latest-v24.x/api/stream.html#event-data) · [L'événement end](https://nodejs.org/docs/latest-v24.x/api/stream.html#event-end) · [fsPromises.writeFile](https://nodejs.org/docs/latest-v24.x/api/fs.html#fspromiseswritefilefile-data-options) · [Le statut 201 (MDN)](https://developer.mozilla.org/fr/docs/Web/HTTP/Reference/Status/201).

```hint
La structure : `req.on("data", (morceau) => { corps += morceau; });` puis `req.on("end", async () => { let livre; try { livre = JSON.parse(corps); } catch { …400…; return; } if (…champs invalides…) { …400…; return; } … });`. Chaque réponse d'erreur : un `writeHead(400, …)` puis un `end(JSON.stringify({ erreur: "…" }))`.
```

Le contrôle envoie un livre complet, puis deux corps refusés, et regarde le fichier après chaque envoi. Il remet le fichier dans son état de départ à la fin.

```verify
cd ~/byte-layers/node/http 2>/dev/null || { echo "Le dossier ~/byte-layers/node/http n'existe pas : reprenez l'étape 01."; exit 1; }
LOG=$(mktemp)
PORT=3049 node server.js > "$LOG" 2>&1 &
PID=$!
F=~/byte-layers/node/http/data/livres.json; SAUVE=$(mktemp); cp "$F" "$SAUVE"
trap 'kill $PID 2>/dev/null; cp "$SAUVE" "$F"' EXIT
B=http://localhost:3049
for i in $(seq 1 25); do curl -s -o /dev/null "$B/" && break; sleep 0.2; done
curl -s -o /dev/null "$B/" || { echo "server.js ne démarre pas (le contrôle le lance sur le port 3049) :"; tail -5 "$LOG"; exit 1; }
r=$(curl -s -w ' %{http_code}' -X POST -H 'Content-Type: application/json' -d '{"titre":"Verif","auteur":"Contrôle","annee":2026}' "$B/livres")
[ "${r##* }" = 201 ] || { echo "Un livre complet doit être accepté avec 201 (reçu : ${r##* }). Lisez le terminal du serveur."; exit 1; }
curl -s -o /dev/null -D - -X POST -d '{"titre":"Verif2","auteur":"Contrôle","annee":2026}' "$B/livres" | grep -qi '^location: /livres' || { echo "La réponse 201 doit porter l'en-tête Location: /livres."; exit 1; }
grep -q '"Verif"' "$F" || { echo "Le livre accepté doit être écrit dans data/livres.json."; exit 1; }
curl -s -H 'Accept: application/json' "$B/livres" | grep -q '"Verif"' || { echo "Le livre ajouté doit apparaître dans GET /livres."; exit 1; }
avant=$(cat "$F")
[ "$(curl -s -o /dev/null -w '%{http_code}' -X POST -d 'pas du json' "$B/livres")" = 400 ] || { echo "Un corps qui n'est pas du JSON doit être refusé avec 400, sans faire tomber le serveur."; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' -X POST -d '{"titre":"Sans auteur","annee":2026}' "$B/livres")" = 400 ] || { echo "Un livre sans auteur doit être refusé avec 400."; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' -X POST -d '{"titre":"T","auteur":"A","annee":"1979"}' "$B/livres")" = 400 ] || { echo "Une année qui n'est pas un nombre entier doit être refusée avec 400."; exit 1; }
[ "$(cat "$F")" = "$avant" ] || { echo "Un livre refusé ne doit pas modifier le fichier."; exit 1; }
echo "POST /livres enregistre un livre complet (201) et refuse le reste (400) sans toucher au fichier."
```

````solution
`server.js`, l'import et la nouvelle branche :

```javascript
import { readFile, writeFile } from "node:fs/promises";
// …
  } else if (req.method === "POST" && url.pathname === "/livres") {
    let corps = "";
    req.on("data", (morceau) => {
      corps += morceau;
    });
    req.on("end", async () => {
      let livre;
      try {
        livre = JSON.parse(corps);
      } catch {
        res.writeHead(400, { "Content-Type": "application/json; charset=utf-8" });
        res.end(JSON.stringify({ erreur: "Le corps n'est pas du JSON" }));
        return;
      }
      if (typeof livre.titre !== "string" || typeof livre.auteur !== "string" || !Number.isInteger(livre.annee)) {
        res.writeHead(400, { "Content-Type": "application/json; charset=utf-8" });
        res.end(JSON.stringify({ erreur: "Il faut un titre, un auteur et une année" }));
        return;
      }
      const livres = JSON.parse(await readFile(DONNEES, "utf8"));
      const nouveau = { titre: livre.titre, auteur: livre.auteur, annee: livre.annee };
      livres.push(nouveau);
      await writeFile(DONNEES, JSON.stringify(livres, null, 2) + "\n");
      res.writeHead(201, { "Content-Type": "application/json; charset=utf-8", Location: "/livres" });
      res.end(JSON.stringify(nouveau));
    });
  } else {
```

Le fichier complet, écrit par une commande :

```bash
cat > ~/byte-layers/node/http/server.js <<'EOF'
import { createServer } from "node:http";
import { readFile, writeFile } from "node:fs/promises";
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
  } else if (req.method === "POST" && url.pathname === "/livres") {
    let corps = "";
    req.on("data", (morceau) => {
      corps += morceau;
    });
    req.on("end", async () => {
      let livre;
      try {
        livre = JSON.parse(corps);
      } catch {
        res.writeHead(400, { "Content-Type": "application/json; charset=utf-8" });
        res.end(JSON.stringify({ erreur: "Le corps n'est pas du JSON" }));
        return;
      }
      if (typeof livre.titre !== "string" || typeof livre.auteur !== "string" || !Number.isInteger(livre.annee)) {
        res.writeHead(400, { "Content-Type": "application/json; charset=utf-8" });
        res.end(JSON.stringify({ erreur: "Il faut un titre, un auteur et une année" }));
        return;
      }
      const livres = JSON.parse(await readFile(DONNEES, "utf8"));
      const nouveau = { titre: livre.titre, auteur: livre.auteur, annee: livre.annee };
      livres.push(nouveau);
      await writeFile(DONNEES, JSON.stringify(livres, null, 2) + "\n");
      res.writeHead(201, { "Content-Type": "application/json; charset=utf-8", Location: "/livres" });
      res.end(JSON.stringify(nouveau));
    });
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

## 03.2 - Observer la requête et la réponse

<!-- goal: run, observe -->

Envoyez un vrai livre avec `curl -i`, qui montre la réponse entière. `-H` pose l'en-tête `Content-Type` de la requête, `-d` son corps (et fait de la requête un `POST`) :

```bash
curl -i -X POST -H "Content-Type: application/json" -d '{"titre":"Kindred","auteur":"Octavia E. Butler","annee":1979}' http://localhost:3043/livres
```

La réponse commence par `HTTP/1.1 201 Created`, puis `Location: /livres` : vos en-têtes. Ouvrez `~/byte-layers/node/http/data/livres.json` dans l'éditeur : Kindred y est, en dernier, indenté comme les autres. Rechargez `http://localhost:3043/livres` dans le navigateur : il a sa ligne dans le tableau.

Observez maintenant ce qu'un client reçoit quand il se trompe :

```bash
curl -i -X POST -d "titre=Kindred" http://localhost:3043/livres
```

`400 Bad Request` et `{"erreur":"Le corps n'est pas du JSON"}` : ce client a envoyé un formulaire, pas du JSON. Votre serveur ne lit pas l'en-tête `Content-Type` de la requête : il essaie `JSON.parse` sur tout. C'est un choix ; un serveur plus strict répondrait `415 Unsupported Media Type` à tout ce qui n'annonce pas `application/json`. Encore une ligne que vous auriez à écrire.

> 🧪 **Expérience** : retirez le `try` et le `catch` autour du `JSON.parse` (gardez `livre = JSON.parse(corps);`), enregistrez, et renvoyez `-d "titre=Kindred"`. curl s'arrête sur `Empty reply from server`, et le terminal du serveur affiche `SyntaxError: Unexpected token 'i', "titre=Kindred" is not valid JSON`, puis `Failed running 'server.js'` : l'erreur n'est rattrapée par personne, et elle arrête **tout le serveur**, pour tous les clients. `node --watch` attend que vous enregistriez le fichier pour le relancer. Remettez le `try`.

```acknowledge
J'ai vu le 201 et le 400
```
