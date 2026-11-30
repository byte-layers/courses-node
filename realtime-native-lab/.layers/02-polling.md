---
title: "02 - Le polling : redemander toutes les secondes"
description: "Vous écrivez la page qui redemande le numéro toutes les secondes, puis la route GET /number qui le renvoie en JSON. Puis vous comptez, dans l'onglet Réseau, les requêtes qui ne rapportent rien de neuf."
---

Le plus simple, pour suivre un numéro qui change, c'est de le **redemander régulièrement** : c'est le **polling** (de *to poll*, sonder). La page envoie une requête toutes les secondes ; le serveur répond le numéro du moment, qu'il ait changé ou non.

## 02.1 - La page qui redemande toutes les secondes

<!-- goal: implement -->

La page affiche le numéro dans un grand paragraphe, `#number`, et c'est son `<script>` qui le tient à jour. Pour le polling, il le redemande toutes les secondes : **`setInterval(fonction, 1000)`** appelle la fonction toutes les 1000 millisecondes ; la fonction demande `/number` avec **`fetch`**, lit la réponse en JSON avec **`response.json()`**, et affiche son champ `number`. La page attendra donc du serveur une réponse de la forme `{"number":7}` : c'est la section suivante.

🚧 **À écrire** : créez dans le dossier `~/byte-layers/node/realtime/public` le fichier **polling.html**, avec le contenu suivant, et complétez les `TODO` du `<script>`.

```html
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Guichet : polling</title>
  <link rel="icon" href="data:,">
  <style>
    body { font-family: system-ui, sans-serif; text-align: center; margin-top: 4rem; }
    #number { font-size: 6rem; font-weight: bold; }
  </style>
</head>
<body>
  <h1>Numéro appelé</h1>
  <p id="number">…</p>
  <p>polling : une requête par seconde</p>
  <script>
    const display = document.querySelector("#number");

    // TODO : toutes les 1000 ms, avec setInterval(…), une fonction async qui
    //        demande "/number" avec fetch, lit la réponse en JSON
    //        (response.json()) et écrit son champ number dans display.textContent
  </script>
</body>
</html>
```

La ligne `<link rel="icon" href="data:,">` donne à la page une icône vide, pour que le navigateur ne demande pas `favicon.ico` : l'onglet Réseau ne montrera que les requêtes du compteur.

📖 [`setInterval`](https://developer.mozilla.org/fr/docs/Web/API/Window/setInterval) · [`fetch`](https://developer.mozilla.org/fr/docs/Web/API/Window/fetch) · [`Response.json()`](https://developer.mozilla.org/fr/docs/Web/API/Response/json) (MDN).

```hint
`setInterval(async () => { … }, 1000);` : dans la fonction, `const response = await fetch("/number");`, puis `const data = await response.json();` et `display.textContent = data.number;`.
```

Le contrôle suivant relit le `<script>` de la page : sa syntaxe, l'intervalle d'une seconde, la requête `/number`, la lecture en JSON et l'affichage.

```verify
F=~/byte-layers/node/realtime/public/polling.html
[ -f "$F" ] || { echo "Il n'y a pas de $F : créez la page avec le contenu ci-dessus."; exit 1; }
JS=$(mktemp).mjs
sed -n '/<script>/,/<\/script>/p' "$F" | sed '1d;$d' > "$JS"
[ -s "$JS" ] || { echo "La page n'a pas de <script> : gardez la balise du squelette."; exit 1; }
node --check "$JS" 2>/dev/null || { echo "Le <script> de polling.html contient une erreur de syntaxe :"; node --check "$JS" 2>&1 | grep -m1 Error; exit 1; }
grep -q 'TODO' "$F" && { echo "Il reste un TODO dans polling.html : complétez-le, puis effacez le commentaire."; exit 1; }
grep -q 'setInterval' "$JS" || { echo "Le script n'appelle pas setInterval : la page doit redemander toutes les secondes."; exit 1; }
grep -Eq "fetch\(\s*[\"'\`]/number[\"'\`]" "$JS" || { echo "Le script ne demande pas /number avec fetch(\"/number\")."; exit 1; }
grep -q '1000' "$JS" || { echo "L'intervalle n'est pas de 1000 ms : setInterval(…, 1000)."; exit 1; }
grep -q '\.json()' "$JS" || { echo "Le script ne lit pas la réponse en JSON : await response.json()."; exit 1; }
grep -Eq 'textContent\s*=.*number' "$JS" || { echo "Le script n'écrit pas le numéro reçu dans la page : display.textContent = data.number."; exit 1; }
echo "La page redemande /number toutes les secondes et affiche le numéro reçu."
```

````solution
`~/byte-layers/node/realtime/public/polling.html`, le `<script>` :

```html
  <script>
    const display = document.querySelector("#number");

    setInterval(async () => {
      const response = await fetch("/number");
      const data = await response.json();
      display.textContent = data.number;
    }, 1000);
  </script>
```

La page complète, écrite par une commande :

```bash
cat > ~/byte-layers/node/realtime/public/polling.html <<'EOF'
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Guichet : polling</title>
  <link rel="icon" href="data:,">
  <style>
    body { font-family: system-ui, sans-serif; text-align: center; margin-top: 4rem; }
    #number { font-size: 6rem; font-weight: bold; }
  </style>
</head>
<body>
  <h1>Numéro appelé</h1>
  <p id="number">…</p>
  <p>polling : une requête par seconde</p>
  <script>
    const display = document.querySelector("#number");

    setInterval(async () => {
      const response = await fetch("/number");
      const data = await response.json();
      display.textContent = data.number;
    }, 1000);
  </script>
</body>
</html>
EOF
```
````

## 02.2 - Répondre le numéro en JSON

<!-- goal: implement -->

Le serveur appelle `number(req, res)` à chaque requête `GET /number`. C'est un serveur `node:http` classique : un en-tête, puis le corps.

🚧 **À écrire** : remplacez le contenu de `polling.js` par le squelette suivant, et complétez les deux `TODO`.

```js
import { counter } from './counter.js';

export function number(req, res) {
  // TODO : le statut 200 et l'en-tête Content-Type application/json,
  //        avec res.writeHead(…)
  // TODO : le corps { number: counter.number } transformé en texte
  //        par JSON.stringify, et envoyé par res.end(…)
}
```

Enregistrez : `node --watch` relance le serveur dans le terminal **Serveur**.

📖 [`response.writeHead`](https://nodejs.org/api/http.html#responsewriteheadstatuscode-statusmessage-headers) · [`response.end`](https://nodejs.org/api/http.html#responseenddata-encoding-callback) (documentation de Node.js).

```hint
`res.writeHead(200, { 'Content-Type': 'application/json' })`, puis `res.end(JSON.stringify(…))` avec un objet qui a une seule clé, `number`.
```

Le contrôle suivant démarre votre serveur sur le port 3069, demande `/number` deux fois à une seconde d'écart, et attend deux numéros en JSON, le second plus grand :

```verify
D=~/byte-layers/node/realtime
cd "$D" 2>/dev/null || { echo "Le dossier $D n'existe pas : reprenez l'étape 01."; exit 1; }
LOG=$(mktemp)
PORT=3069 TICK_MS=300 node server.js > "$LOG" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null' EXIT
for i in $(seq 1 25); do curl -s -o /dev/null http://localhost:3069/stats && break; sleep 0.2; done
curl -s -o /dev/null http://localhost:3069/stats || { echo "Votre serveur ne démarre pas :"; tail -5 "$LOG"; exit 1; }
TYPE=$(curl -s -o /dev/null -w '%{content_type}' http://localhost:3069/number)
case "$TYPE" in application/json*) ;; *) echo "GET /number répond avec le Content-Type « $TYPE » au lieu de application/json."; exit 1 ;; esac
A=$(curl -s http://localhost:3069/number); sleep 1; B=$(curl -s http://localhost:3069/number)
node -e '
const [a, b] = process.argv.slice(1).map((t) => { try { return JSON.parse(t).number; } catch { return undefined; } });
if (!Number.isInteger(a) || !Number.isInteger(b)) { console.log("GET /number doit répondre un objet JSON avec un champ number, par exemple {\"number\":7} ; reçu : " + process.argv[1]); process.exit(1); }
if (b <= a) { console.log("Le numéro n’avance pas entre deux demandes (" + a + " puis " + b + ") : renvoyez counter.number à chaque requête."); process.exit(1); }
console.log("GET /number répond le numéro appelé en JSON : " + a + ", puis " + b + " une seconde plus tard.");
' "$A" "$B"
```

````solution
`polling.js` :

```js
import { counter } from './counter.js';

export function number(req, res) {
  res.writeHead(200, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify({ number: counter.number }));
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/node/realtime/polling.js <<'EOF'
import { counter } from './counter.js';

export function number(req, res) {
  res.writeHead(200, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify({ number: counter.number }));
}
EOF
```
````

## 02.3 - Compter les requêtes dans l'onglet Réseau

<!-- goal: run, observe -->

Ouvrez http://localhost:3060/polling.html. Le numéro s'affiche et change toutes les trois secondes. Ouvrez les outils de développement (F12, ou Cmd+Option+I sur macOS), onglet **Réseau** (*Network*), et regardez-le pendant quelques secondes :

```gallery
- src: assets/02-polling-page.png
  caption: "La page polling.html : le numéro appelé, redemandé toutes les secondes"
- src: assets/02-polling-network.png
  caption: "L'onglet Network : une requête number par seconde, chacune de 0,2 ko"
```

Une ligne `number` s'ajoute **chaque seconde**, avec le statut `200`, en quelques millisecondes. Le numéro, lui, ne change que toutes les trois secondes : **deux requêtes sur trois** reviennent avec le même numéro que la précédente. Cliquez une ligne, puis l'onglet **Response** : `{"number":12}`, et la suivante dit souvent la même chose.

Après une trentaine de secondes, demandez les statistiques du serveur dans le premier terminal :

```bash
curl http://localhost:3060/stats
```

Le compteur `polling` vaut environ le nombre de secondes passées depuis l'ouverture de la page :

```json
{"polling":31,"long-polling":0,"sse":0,"websocket":0}
```

> ⚖️ **Le réglage du polling est un compromis.** Toutes les secondes, la page affiche le nouveau numéro avec au plus une seconde de retard, mais envoie deux requêtes inutiles sur trois. Toutes les dix secondes, elle en envoie moins, mais affiche le numéro jusqu'à dix secondes trop tard. Et chaque page ouverte multiplie la charge : mille visiteurs, mille requêtes par seconde, presque toutes pour rien.

Fermez l'onglet de la page avant de passer à la suite.
