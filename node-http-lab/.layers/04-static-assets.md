---
title: "04 - Les fichiers statiques, et le bilan"
description: "Servir une feuille de style depuis un dossier public avec le bon Content-Type, moins guidé ; voir la requête du CSS dans l'onglet Réseau ; faire le bilan de tout ce que le serveur a demandé d'écrire à la main ; nettoyer."
---

Les pages sont justes, mais nues. Une feuille de style, `public/style.css`, va les habiller. Seulement, un navigateur qui lit `<link rel="stylesheet" href="/static/style.css">` envoie **une requête de plus** à votre serveur, `GET /static/style.css`, et votre serveur n'a aucune route pour elle. Servir un fichier, c'est encore du code à écrire.

Cette étape est **moins guidée** : vous savez désormais écrire une route, lire un fichier et poser un en-tête. Vous avez la consigne, un indice et la solution en recours. La section 04.1 est du **support** (la feuille de style).

## 04.1 - La feuille de style

```exec
mkdir -p ~/byte-layers/node/http/public && cat > ~/byte-layers/node/http/public/style.css <<'EOF'
body { font-family: system-ui, sans-serif; max-width: 42rem; margin: 2rem auto; color: #1e293b; }
table { width: 100%; border-collapse: collapse; }
th, td { border-bottom: 1px solid #cbd5e1; padding: 0.4rem; text-align: left; }
EOF
```

## 04.2 - Servir les fichiers du dossier public

<!-- goal: implement -->

🚧 **À écrire** : dans `server.js`, servez les fichiers du dossier `public` sous l'adresse `/static/` :

- une requête `GET` dont le chemin commence par `/static/` lit le fichier de même nom dans `public` (`/static/style.css` sert `public/style.css`) et le renvoie avec le **bon `Content-Type`**, choisi d'après l'extension : `text/css; charset=utf-8` pour un `.css`, `image/svg+xml` pour un `.svg`, `application/octet-stream` pour une extension inconnue ;
- un fichier absent répond **404** `Fichier introuvable` : `readFile` lève alors une erreur, à rattraper ;
- les deux pages, l'accueil et la liste, chargent la feuille avec `<link rel="stylesheet" href="/static/style.css">`, dans le `<head>` de `pageLivres` et en tête du HTML de l'accueil ; l'accueil gagne aussi un lien vers la liste, `<p><a href="/livres">Les livres</a></p>`.

📖 [path.extname](https://nodejs.org/docs/latest-v24.x/api/path.html#pathextnamepath) · [fsPromises.readFile](https://nodejs.org/docs/latest-v24.x/api/fs.html#fspromisesreadfilepath-options) · [Les types MIME courants (MDN)](https://developer.mozilla.org/fr/docs/Web/HTTP/Guides/MIME_types/Common_types).

```hint
Trois questions, une par ligne de la consigne : quel fichier du disque correspond à l'adresse demandée ? quel type annoncer pour lui ? que répondre si sa lecture échoue ? Vous avez déjà écrit chacun de ces gestes dans les étapes précédentes : un chemin construit avec `join`, un en-tête posé par `writeHead`, une erreur rattrapée par `try`.
```

```hint
Pour le type, une table `TYPES` indexée par l'extension, que donne **`extname`** (de `node:path`). `const PUBLIC = join(import.meta.dirname, "public");` en tête. Dans la branche : `const fichier = join(PUBLIC, url.pathname.slice("/static/".length));`, puis `readFile(fichier)` sans encodage (un fichier peut être une image), dans un `try`. Le `Content-Type` : `TYPES[extname(fichier)] ?? "application/octet-stream"`.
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
[ "$(curl -s -o /dev/null -w '%{http_code}' "$B/static/style.css")" = 200 ] || { echo "GET /static/style.css doit répondre 200 avec le contenu de public/style.css."; exit 1; }
curl -s -o /dev/null -w '%{content_type}' "$B/static/style.css" | grep -q '^text/css' || { echo "La feuille de style doit partir avec Content-Type: text/css; sans lui, le navigateur l'ignore."; exit 1; }
curl -s "$B/static/style.css" | grep -q 'border-collapse' || { echo "/static/style.css doit renvoyer le contenu du fichier public/style.css."; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' "$B/static/absent.css")" = 404 ] || { echo "Un fichier absent doit répondre 404, sans faire tomber le serveur."; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' --path-as-is "$B/static/../server.js")" = 404 ] || { echo "/static/../server.js ne doit pas renvoyer le code du serveur."; exit 1; }
curl -s "$B/livres" | grep -q 'href="/static/style.css"' || { echo "La page /livres doit charger /static/style.css dans son <head>."; exit 1; }
curl -s "$B/" | grep -q 'href="/static/style.css"' || { echo "La page d'accueil doit charger /static/style.css."; exit 1; }
curl -s "$B/" | grep -q 'href="/livres"' || { echo "La page d'accueil doit avoir un lien vers /livres."; exit 1; }
echo "Les fichiers statiques sont servis, avec le bon type, et 404 pour un absent."
```

````solution
`server.js`, les parties qui changent :

```javascript
import { join, extname } from "node:path";
// …
const PUBLIC = join(import.meta.dirname, "public");
const TYPES = { ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml" };
// …
<head><meta charset="utf-8"><title>Livres</title><link rel="stylesheet" href="/static/style.css"></head>
// …
    res.end('<!DOCTYPE html><title>Bibliothèque</title><link rel="stylesheet" href="/static/style.css"><h1>Bibliothèque</h1><p><a href="/livres">Les livres</a></p>');
// …
  } else if (req.method === "GET" && url.pathname.startsWith("/static/")) {
    const fichier = join(PUBLIC, url.pathname.slice("/static/".length));
    const type = TYPES[extname(fichier)];
    try {
      const contenu = await readFile(fichier);
      res.writeHead(200, { "Content-Type": type ?? "application/octet-stream" });
      res.end(contenu);
    } catch {
      res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
      res.end("Fichier introuvable\n");
    }
  } else {
```

Le fichier complet, écrit par une commande :

```bash
cat > ~/byte-layers/node/http/server.js <<'EOF'
import { createServer } from "node:http";
import { readFile, writeFile } from "node:fs/promises";
import { join, extname } from "node:path";

const PORT = Number(process.env.PORT ?? 3043);
const DONNEES = join(import.meta.dirname, "data", "livres.json");
const PUBLIC = join(import.meta.dirname, "public");
const TYPES = { ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml" };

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
<head><meta charset="utf-8"><title>Livres</title><link rel="stylesheet" href="/static/style.css"></head>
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
    res.end('<!DOCTYPE html><title>Bibliothèque</title><link rel="stylesheet" href="/static/style.css"><h1>Bibliothèque</h1><p><a href="/livres">Les livres</a></p>');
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
  } else if (req.method === "GET" && url.pathname.startsWith("/static/")) {
    const fichier = join(PUBLIC, url.pathname.slice("/static/".length));
    const type = TYPES[extname(fichier)];
    try {
      const contenu = await readFile(fichier);
      res.writeHead(200, { "Content-Type": type ?? "application/octet-stream" });
      res.end(contenu);
    } catch {
      res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
      res.end("Fichier introuvable\n");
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

> ⚠️ **Un fichier hors du dossier `public`.** Un client malveillant peut demander `/static/../server.js` pour lire votre code. Ici, `new URL` réduit les `..` du chemin avant votre code (le contrôle l'a vérifié) et rien ne décode les `%2f` : le chemin reste dans `public`. Mais ajoutez un `decodeURIComponent` pour servir des noms de fichiers à espaces, et `/static/..%2fserver.js` redevient `../server.js`. Un vrai serveur de fichiers vérifie que le chemin final commence bien par le dossier public : une règle de plus à connaître et à écrire.

## 04.3 - Voir la requête de la feuille de style

<!-- goal: observe -->

Rechargez `http://localhost:3043/livres`, l'onglet **Réseau** des outils de développement ouvert. Cliquez la ligne `style.css`.

```gallery
- src: assets/http-livres-style.png
  caption: "/livres avec sa feuille de style"
- src: assets/http-style-network.png
  caption: "Onglet Réseau : deux requêtes, la page puis style.css, servie en text/css"
```

Deux requêtes pour une page : le document `livres`, puis `style.css`, que le navigateur a demandée en lisant le `<link>`. Son en-tête `Accept` vaut cette fois `text/css,*/*;q=0.1`. Le terminal du serveur a écrit deux lignes, `GET /livres` et `GET /static/style.css`. Chaque image, chaque script d'une page passerait de même par votre code.

## 04.4 - Le bilan : ce que vous avez écrit vous-même

Relisez `server.js` : une centaine de lignes, et chacune est à vous. Voici ce que l'API de Node vous a laissé à écrire, et ce qu'un framework comme Express écrit à votre place :

| Ce que fait votre serveur | Avec `node:http`, vous avez écrit | Avec Express |
|---|---|---|
| choisir une route | des `if` sur `req.method` et `url.pathname`, une branche 404 à la fin | `app.get("/livres", …)` ; 404 par défaut |
| lire les paramètres | `new URL(req.url, …)` et `searchParams.get` | `req.query.auteur` |
| répondre en JSON | `writeHead(200, { "Content-Type": … })` puis `end(JSON.stringify(…))` | `res.json(livres)` |
| construire une page | des gabarits de texte, et `echapper` pour chaque valeur | `res.render("livres", { livres })` avec un moteur de vues qui échappe |
| lire le corps d'un `POST` | `data`, `end`, `JSON.parse` dans un `try` | `express.json()`, puis `req.body` |
| servir les fichiers | `readFile`, une table de types, un 404, la question des `..` | `express.static("public")` |

Rien de ce code n'était difficile, mais tout était à écrire, et chaque oubli (un `res.end`, un `try`, un type) se paie par un client qui attend ou un serveur qui tombe. C'est le travail que reprennent les frameworks : [Les frameworks web de Node](https://byte-layers.com/fr/bits/node-frameworks) les présente, et [Un site d'emprunts avec Express](https://byte-layers.com/fr/labs/express-web-lab) refait un site de ce genre avec Express.

## Récap

- Un serveur `node:http` est **une fonction** appelée à chaque requête ; **`node --watch`** le relance à chaque enregistrement.
- Les **routes** sont des conditions sur la méthode et le chemin, découpé par **`new URL`** ; la dernière branche répond **404**.
- Une même ressource peut avoir deux **représentations**, choisies par la route (`/livres.json`) ou par l'en-tête **`Accept`** ; le **`Content-Type`** dit au client laquelle il reçoit.
- Le corps d'un `POST` arrive **par morceaux** (`data`, `end`) ; on le décode dans un `try`, on le **valide**, et on répond **201** ou **400**.
- Un **fichier statique**, c'est une requête de plus : lire le fichier, poser son type, répondre 404 s'il manque, et garder le chemin dans son dossier.

## Nettoyage

Arrêtez le serveur avec Ctrl+C dans son terminal, puis supprimez le dossier du lab :

```exec
rm -rf ~/byte-layers/node/http
```
