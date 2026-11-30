---
title: "02 - Une recherche, avec un User-Agent et un délai maximal"
description: "Écrire la fonction search : construire l'URL avec URLSearchParams, appeler fetch avec un en-tête User-Agent et AbortSignal.timeout, vérifier response.ok, lire le JSON et rendre le premier résultat ou null ; la tester contre la copie locale de l'API."
---

Tout l'outil repose sur une seule opération : chercher un livre par son titre et son auteur, et rendre le premier résultat. Cette étape l'écrit, avec deux gestes de politesse dès le départ : s'identifier, et ne pas attendre indéfiniment.

## 02.1 - Écrire `search(title, author)`

<!-- goal: implement, connect -->

**`fetch(url, options)`** envoie une requête HTTP et rend, avec `await`, une **réponse** : `response.ok` vaut `true` si le **code de statut** est entre 200 et 299 (200 veut dire « voici ce que vous demandiez »), et `await response.json()` lit son corps en JSON. Trois détails comptent ici :

| Détail | Pourquoi | Avec quoi |
|---|---|---|
| les paramètres de l'URL | un titre contient des espaces et des accents, qu'il faut **encoder** (`L'Étranger` devient `L%27%C3%89tranger`) | `new URLSearchParams({ title, author, … })`, que l'on colle après `?` |
| l'en-tête `User-Agent` | la règle d'Open Library : le nom de l'outil et un e-mail de contact | l'option `headers` de `fetch` |
| un délai maximal | un service lent ne doit pas bloquer l'outil sans fin : après 15 secondes, on abandonne | l'option `signal: AbortSignal.timeout(15_000)` |

🚧 **À écrire** : créez `~/byte-layers/node/openlibrary-enrich/enrich.mjs` avec ce début, puis écrivez la fonction `search` et les trois dernières lignes, qui la lancent sur le titre et l'auteur donnés en arguments.

```javascript
// enrich.mjs : complète une liste de livres avec l'API search d'Open Library

const BASE_URL = process.env.OPENLIBRARY_URL ?? "https://openlibrary.org";
const USER_AGENT = "byte-layers-enrich/1.0 (vous@exemple.fr)";

// Une requête : le premier résultat, ou null si la recherche ne trouve rien
async function search(title, author) {
  // TODO : les paramètres title, author, fields (key,title,author_name,
  //        first_publish_year,isbn) et limit (1), avec URLSearchParams
  // TODO : fetch de `${BASE_URL}/search.json?${params}`, avec l'en-tête
  //        User-Agent et un délai maximal de 15 secondes
  // TODO : si la réponse n'est pas ok, lever une Error avec le code de statut
  // TODO : rendre le premier élément de docs, ou null s'il n'y en a pas
}

// TODO : le titre et l'auteur sont les deux arguments de la commande ;
//        afficher le résultat de search sur stdout, en JSON indenté
```

`BASE_URL` vaut l'adresse d'Open Library, sauf si la **variable d'environnement** `OPENLIBRARY_URL` en donne une autre : c'est ainsi que les vérifications dirigent votre outil vers la copie locale. Remplacez `vous@exemple.fr` par votre adresse si vous comptez vous servir de l'outil pour de vrai.

📖 [`fetch` et ses options `headers` et `signal` (MDN)](https://developer.mozilla.org/fr/docs/Web/API/Window/fetch) · [`URLSearchParams` (MDN)](https://developer.mozilla.org/fr/docs/Web/API/URLSearchParams) · [`AbortSignal.timeout` (MDN)](https://developer.mozilla.org/fr/docs/Web/API/AbortSignal/timeout_static) · [`Response.ok` (MDN)](https://developer.mozilla.org/fr/docs/Web/API/Response/ok)

```hint
`const response = await fetch(`${BASE_URL}/search.json?${params}`, { headers: { "User-Agent": USER_AGENT }, signal: AbortSignal.timeout(15_000) });`. Puis `if (!response.ok) throw new Error(`HTTP ${response.status}`);` et `return data.docs[0] ?? null;`. Les arguments : `const [title, author] = process.argv.slice(2);`. Un `await` peut s'écrire directement dans le fichier, hors de toute fonction, dans un module `.mjs`.
```

Le contrôle lance la copie locale de l'API sur le port 3025, y dirige votre outil avec `OPENLIBRARY_URL`, cherche *Dune* puis un livre inconnu, et lit le journal des requêtes reçues.

```verify
cd ~/byte-layers/node/openlibrary-enrich 2>/dev/null && [ -f tools/fake-openlibrary.mjs ] || { echo "La copie locale de l'API manque dans ~/byte-layers/node/openlibrary-enrich/tools : jouez l'étape 01."; exit 1; }
[ -f enrich.mjs ] || { echo "Il n'y a pas encore de enrich.mjs dans ~/byte-layers/node/openlibrary-enrich."; exit 1; }
rm -f /tmp/ol-journal.txt
node tools/fake-openlibrary.mjs 3025 /tmp/ol-journal.txt 2>/dev/null & server=$!
trap 'kill $server 2>/dev/null' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null http://127.0.0.1:3025/ && break; sleep 0.3; done
kill -0 $server 2>/dev/null || { echo "La copie locale de l'API n'a pas démarré : le port 3025 est peut-être pris par un autre programme."; exit 1; }
export OPENLIBRARY_URL=http://127.0.0.1:3025
out=$(node enrich.mjs "Dune" "Frank Herbert" 2>/tmp/ol-err.txt) || { echo "L'outil sort en erreur sur Dune :"; head -5 /tmp/ol-err.txt; exit 1; }
printf '%s' "$out" | node -e '
let doc; try { doc = JSON.parse(require("fs").readFileSync(0, "utf8")); } catch { console.log("La sortie standard doit être du JSON : JSON.stringify(doc, null, 2)."); process.exit(1); }
if (!doc || doc.key !== "/works/OL893414W" || doc.first_publish_year !== 1965) { console.log("Pour Dune, attendu le premier élément de docs (key /works/OL893414W, first_publish_year 1965), trouvé " + JSON.stringify(doc)); process.exit(1); }
' || exit 1
out=$(node enrich.mjs "Chroniques du jardin imaginaire" "Inès Morel" 2>/dev/null)
[ "$(printf '%s' "$out" | tr -d '[:space:]')" = "null" ] || { echo "Pour un livre inconnu, docs est vide : attendu null, trouvé $out"; exit 1; }
node -e '
const lines = require("fs").readFileSync("/tmp/ol-journal.txt", "utf8").trim().split("\n").map(JSON.parse).filter((l) => l.title);
const dune = lines.find((l) => l.title === "Dune");
if (!dune) { console.log("La copie locale n a reçu aucune recherche de Dune : le paramètre title est-il dans l URL ?"); process.exit(1); }
if (!/@/.test(dune.ua) || dune.ua === "node") { console.log(`User-Agent reçu : « ${dune.ua} ». Il doit donner le nom de l outil et un e-mail : l option headers de fetch.`); process.exit(1); }
' || exit 1
grep -q "AbortSignal.timeout" enrich.mjs || { echo "Ajoutez un délai maximal à fetch : signal: AbortSignal.timeout(15_000)."; exit 1; }
echo "search trouve Dune, rend null pour un livre inconnu, et s'identifie."
```

````solution
`enrich.mjs` :

```javascript
// enrich.mjs : complète une liste de livres avec l'API search d'Open Library

const BASE_URL = process.env.OPENLIBRARY_URL ?? "https://openlibrary.org";
const USER_AGENT = "byte-layers-enrich/1.0 (vous@exemple.fr)";

// Une requête : le premier résultat, ou null si la recherche ne trouve rien
async function search(title, author) {
  const params = new URLSearchParams({
    title,
    author,
    fields: "key,title,author_name,first_publish_year,isbn",
    limit: "1",
  });
  const response = await fetch(`${BASE_URL}/search.json?${params}`, {
    headers: { "User-Agent": USER_AGENT },
    signal: AbortSignal.timeout(15_000),
  });
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const data = await response.json();
  return data.docs[0] ?? null;
}

const [title, author] = process.argv.slice(2);
const doc = await search(title, author);
console.log(JSON.stringify(doc, null, 2));
```

Pour écrire ce fichier d'un coup depuis le terminal, ce bloc le remplace par la solution :

```bash
cat > ~/byte-layers/node/openlibrary-enrich/enrich.mjs <<'EOF'
// enrich.mjs : complète une liste de livres avec l'API search d'Open Library

const BASE_URL = process.env.OPENLIBRARY_URL ?? "https://openlibrary.org";
const USER_AGENT = "byte-layers-enrich/1.0 (vous@exemple.fr)";

// Une requête : le premier résultat, ou null si la recherche ne trouve rien
async function search(title, author) {
  const params = new URLSearchParams({
    title,
    author,
    fields: "key,title,author_name,first_publish_year,isbn",
    limit: "1",
  });
  const response = await fetch(`${BASE_URL}/search.json?${params}`, {
    headers: { "User-Agent": USER_AGENT },
    signal: AbortSignal.timeout(15_000),
  });
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const data = await response.json();
  return data.docs[0] ?? null;
}

const [title, author] = process.argv.slice(2);
const doc = await search(title, author);
console.log(JSON.stringify(doc, null, 2));
EOF
```
````

## 02.2 - Essayer `search` contre la copie locale

<!-- goal: run, observe -->

Lancez votre outil sur *Hypérion*, à travers `tools/with-fake.sh`, qui démarre la copie locale le temps de la commande.

```exec
cd ~/byte-layers/node/openlibrary-enrich && bash tools/with-fake.sh node enrich.mjs "Hypérion" "Dan Simmons"
```

Le terminal affiche le premier résultat de la recherche :

```text
{
  "key": "/works/OL1963268W",
  "title": "Hyperion",
  "author_name": [
    "Dan Simmons"
  ],
  "first_publish_year": 1989,
  "isbn": [
    "8374805579",
    "9780553283686",
    "1491514973"
  ]
}
```

Regardez le titre : `Hyperion`, sans accent. La copie rejoue ce que le vrai Open Library a répondu le 30 novembre 2026 : le catalogue range souvent un livre sous le titre de son édition originale. Ici, c'est bien la même œuvre, de Dan Simmons, 1989. Mais rien ne garantit que le premier résultat soit toujours le bon livre, et l'outil ne peut pas le deviner : il gardera donc, à côté du titre de la liste, le titre trouvé, pour qu'un humain repère les écarts.
