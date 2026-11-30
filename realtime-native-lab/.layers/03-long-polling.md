---
title: "03 - Le long polling : le serveur garde la requête ouverte"
description: "Vous écrivez la page qui demande le numéro suivant et relance sa question, puis la route qui garde la requête ouverte jusqu'à ce qu'il arrive, avec un abonnement au compteur, un délai maximal et le nettoyage quand le client part. Puis vous comparez, dans l'onglet Réseau, des requêtes qui durent trois secondes au lieu de quelques millisecondes."
---

Le polling pose une question toutes les secondes, et la réponse est souvent « rien de neuf ». Le **long polling** pose la question autrement : « réponds-moi **quand** il y a un nouveau numéro ». Le serveur ne répond pas tout de suite : il **garde la requête ouverte**, et n'envoie la réponse qu'au changement. La page relance aussitôt la question suivante.

## 03.1 - La page qui attend le numéro suivant

<!-- goal: implement -->

La page envoie le dernier numéro qu'elle connaît dans le paramètre **`since`** (« depuis »). La fonction `wait(since)` demande `/number/next?since=…`, affiche la réponse, puis **se rappelle** avec le nouveau numéro : une seule requête est en cours à la fois, et la suivante part dès que la précédente a répondu. Au départ, `wait(0)` : le guichet commence à 1, le serveur répondra donc tout de suite.

🚧 **À écrire** : créez dans le dossier `~/byte-layers/node/realtime/public` le fichier **long-polling.html**, avec le contenu suivant, et complétez les `TODO` du `<script>`.

```html
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Guichet : long polling</title>
  <link rel="icon" href="data:,">
  <style>
    body { font-family: system-ui, sans-serif; text-align: center; margin-top: 4rem; }
    #number { font-size: 6rem; font-weight: bold; }
  </style>
</head>
<body>
  <h1>Numéro appelé</h1>
  <p id="number">…</p>
  <p>long polling : une requête gardée ouverte</p>
  <script>
    const display = document.querySelector("#number");

    async function wait(since) {
      // TODO : demander `/number/next?since=${since}` avec fetch,
      //        lire la réponse en JSON, écrire son champ number dans
      //        display.textContent, puis rappeler wait(…) avec ce numéro
    }
    wait(0);
  </script>
</body>
</html>
```

La page reprend le squelette de celle du polling ; seuls le titre et le `<script>` changent.

📖 [`fetch`](https://developer.mozilla.org/fr/docs/Web/API/Window/fetch) · [les gabarits de texte, `${…}`](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Template_literals) (MDN).

```hint
Dans `wait` : `` const response = await fetch(`/number/next?since=${since}`); ``, `const data = await response.json();`, `display.textContent = data.number;`, puis `wait(data.number);`. Les accents graves (`` ` ``) permettent d'insérer `${since}` dans l'adresse.
```

Le contrôle suivant relit le `<script>` de la page : sa syntaxe, la requête `/number/next?since=…`, l'affichage, et l'appel de `wait` par elle-même.

```verify
F=~/byte-layers/node/realtime/public/long-polling.html
[ -f "$F" ] || { echo "Il n'y a pas de $F : créez la page avec le contenu ci-dessus."; exit 1; }
JS=$(mktemp).mjs
sed -n '/<script>/,/<\/script>/p' "$F" | sed '1d;$d' > "$JS"
[ -s "$JS" ] || { echo "La page n'a pas de <script> : gardez la balise du squelette."; exit 1; }
node --check "$JS" 2>/dev/null || { echo "Le <script> de long-polling.html contient une erreur de syntaxe :"; node --check "$JS" 2>&1 | grep -m1 Error; exit 1; }
grep -q 'TODO' "$F" && { echo "Il reste un TODO dans long-polling.html : complétez-le, puis effacez le commentaire."; exit 1; }
grep -q '/number/next?since=' "$JS" || { echo "Le script ne demande pas /number/next?since=… avec fetch."; exit 1; }
grep -q '\.json()' "$JS" || { echo "Le script ne lit pas la réponse en JSON : await response.json()."; exit 1; }
grep -Eq 'textContent\s*=.*number' "$JS" || { echo "Le script n'écrit pas le numéro reçu dans la page : display.textContent = data.number."; exit 1; }
[ "$(grep -o 'wait(' "$JS" | wc -l)" -ge 3 ] || { echo "wait ne se rappelle pas : après l'affichage, wait(data.number) relance la question."; exit 1; }
echo "La page demande le numéro suivant, l'affiche, et relance la question."
```

````solution
`~/byte-layers/node/realtime/public/long-polling.html`, le `<script>` :

```html
  <script>
    const display = document.querySelector("#number");

    async function wait(since) {
      const response = await fetch(`/number/next?since=${since}`);
      const data = await response.json();
      display.textContent = data.number;
      wait(data.number);
    }
    wait(0);
  </script>
```

La page complète, écrite par une commande :

```bash
cat > ~/byte-layers/node/realtime/public/long-polling.html <<'EOF'
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Guichet : long polling</title>
  <link rel="icon" href="data:,">
  <style>
    body { font-family: system-ui, sans-serif; text-align: center; margin-top: 4rem; }
    #number { font-size: 6rem; font-weight: bold; }
  </style>
</head>
<body>
  <h1>Numéro appelé</h1>
  <p id="number">…</p>
  <p>long polling : une requête gardée ouverte</p>
  <script>
    const display = document.querySelector("#number");

    async function wait(since) {
      const response = await fetch(`/number/next?since=${since}`);
      const data = await response.json();
      display.textContent = data.number;
      wait(data.number);
    }
    wait(0);
  </script>
</body>
</html>
EOF
```
````

## 03.2 - Garder la réponse jusqu'au prochain numéro

<!-- goal: implement -->

Le serveur appelle `nextNumber(req, res, since)`. La réponse `res` reste ouverte tant qu'on n'a pas appelé `res.end` : rien n'oblige à répondre dans la fonction. On peut s'**abonner** au compteur et répondre plus tard, depuis la fonction abonnée. Trois précautions font un long polling propre :

| Cas | Ce qu'on fait | Pourquoi |
|---|---|---|
| le client est en retard (`since` différent du numéro actuel) | répondre tout de suite | il a manqué un numéro : inutile d'attendre |
| aucun numéro pendant 25 secondes | répondre quand même le numéro actuel | un proxy ou un navigateur coupe une requête qui ne répond pas assez vite ; la page relance la question |
| le client s'en va (onglet fermé) | se désabonner, annuler le minuteur | sinon le serveur garde des abonnés morts, et essaie d'écrire dans des réponses fermées |

L'événement **`close`** de `req` signale que la connexion est terminée, quelle qu'en soit la raison.

🚧 **À écrire** : remplacez le contenu de `long-polling.js` par le squelette suivant, et complétez les `TODO`. La fonction `reply` vous est donnée : elle envoie un numéro en JSON, comme à l'étape précédente.

```js
import { counter } from './counter.js';

function reply(res, number) {
  res.writeHead(200, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify({ number }));
}

export function nextNumber(req, res, since) {
  // TODO : si counter.number est différent de since,
  //        répondre tout de suite avec reply(res, …), et s'arrêter là
  // TODO : sinon, s'abonner avec counter.onChange(…) et garder la
  //        fonction de désabonnement qu'il rend, par exemple dans stop ;
  //        au prochain numéro : stop(), annuler le minuteur, reply(…)
  // TODO : un minuteur setTimeout(…) de 25000 ms, gardé dans timer :
  //        stop(), puis reply(…) avec le numéro actuel
  // TODO : sur l'événement 'close' de req (req.on('close', …)) :
  //        stop() et clearTimeout(timer)
}
```

📖 [`setTimeout` et `clearTimeout`](https://nodejs.org/api/timers.html#settimeoutcallback-delay-args) · [l'événement `close` de la requête](https://nodejs.org/api/http.html#event-close-3) (documentation de Node.js).

```hint
La fonction abonnée et le minuteur se référencent l'un l'autre : déclarez les deux avec `const`, l'un après l'autre. La fonction abonnée ne s'exécutera qu'au prochain numéro, quand `timer` existera déjà.
```

```hint
`const stop = counter.onChange((number) => { stop(); clearTimeout(timer); reply(res, number); });`, puis `const timer = setTimeout(() => { … }, 25000);`.
```

Le contrôle suivant démarre votre serveur sur le port 3069 avec un numéro qui avance toutes les secondes. Il demande d'abord avec un `since` dépassé, et attend une réponse immédiate ; puis avec le numéro actuel, et attend que la réponse n'arrive qu'avec le numéro suivant. Enfin, il abandonne une troisième requête au bout de 300 ms, et demande à `/subscribers` s'il reste un abonné au compteur :

```verify
D=~/byte-layers/node/realtime
cd "$D" 2>/dev/null || { echo "Le dossier $D n'existe pas : reprenez l'étape 01."; exit 1; }
LOG=$(mktemp)
PORT=3069 TICK_MS=1000 node server.js > "$LOG" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null' EXIT
for i in $(seq 1 25); do curl -s -o /dev/null http://localhost:3069/stats && break; sleep 0.2; done
curl -s -o /dev/null http://localhost:3069/stats || { echo "Votre serveur ne démarre pas :"; tail -5 "$LOG"; exit 1; }
node --input-type=module -e '
const base = "http://localhost:3069/number/next?since=";
const ask = async (since) => {
  const t = Date.now();
  const res = await fetch(base + since, { signal: AbortSignal.timeout(4000) });
  const text = await res.text();
  let n; try { n = JSON.parse(text).number; } catch {}
  return { n, ms: Date.now() - t, status: res.status, text };
};
const first = await ask(-1);
if (!Number.isInteger(first.n)) { console.log("GET /number/next?since=-1 doit répondre {\"number\":…} tout de suite ; reçu " + first.status + " : " + first.text); process.exit(1); }
if (first.ms > 500) { console.log("Avec un since dépassé, la réponse a mis " + first.ms + " ms : répondez tout de suite quand since diffère du numéro actuel."); process.exit(1); }
const second = await ask(first.n);
if (second.n === first.n) { console.log("Avec since=" + first.n + ", le serveur répond le même numéro au lieu d’attendre le suivant."); process.exit(1); }
if (second.n !== first.n + 1) { console.log("Avec since=" + first.n + ", la réponse devrait être " + (first.n + 1) + " ; reçu : " + second.text); process.exit(1); }
await fetch(base + second.n, { signal: AbortSignal.timeout(300) }).catch(() => {});
await new Promise((resolve) => setTimeout(resolve, 200));
const { subscribers } = await (await fetch("http://localhost:3069/subscribers")).json();
if (subscribers !== 0) { console.log("Une requête abandonnée par le client laisse " + subscribers + " abonné(s) au compteur : sur req.on(\"close\", …), appelez stop() et clearTimeout(timer)."); process.exit(1); }
console.log("Le serveur répond tout de suite à un client en retard, garde la requête ouverte " + second.ms + " ms jusqu’au numéro " + second.n + ", et se désabonne quand le client abandonne.");
' || exit 1
```

Le délai de 25 secondes n'est pas contrôlé : relisez votre code à la lumière du tableau.

````solution
`long-polling.js` :

```js
import { counter } from './counter.js';

function reply(res, number) {
  res.writeHead(200, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify({ number }));
}

export function nextNumber(req, res, since) {
  if (counter.number !== since) return reply(res, counter.number);
  const stop = counter.onChange((number) => {
    stop();
    clearTimeout(timer);
    reply(res, number);
  });
  const timer = setTimeout(() => {
    stop();
    reply(res, counter.number);
  }, 25000);
  req.on('close', () => {
    stop();
    clearTimeout(timer);
  });
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/node/realtime/long-polling.js <<'EOF'
import { counter } from './counter.js';

function reply(res, number) {
  res.writeHead(200, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify({ number }));
}

export function nextNumber(req, res, since) {
  if (counter.number !== since) return reply(res, counter.number);
  const stop = counter.onChange((number) => {
    stop();
    clearTimeout(timer);
    reply(res, number);
  });
  const timer = setTimeout(() => {
    stop();
    reply(res, counter.number);
  }, 25000);
  req.on('close', () => {
    stop();
    clearTimeout(timer);
  });
}
EOF
```
````

## 03.3 - Des requêtes qui durent trois secondes

<!-- goal: run, observe -->

Ouvrez http://localhost:3060/long-polling.html, puis l'onglet **Network** des outils de développement :

```gallery
- src: assets/03-long-polling-network.png
  caption: "L'onglet Network : une requête next toutes les trois secondes, chacune ouverte pendant environ 3 s ; la dernière est encore en attente (pending)"
```

Le rythme a changé : une ligne `next?since=…` toutes les **trois secondes**, au lieu d'une par seconde. Regardez la colonne **Time** : chaque requête dure environ 3 s, le temps que le numéro change. La dernière ligne reste **(pending)**, en attente : c'est la requête que le serveur garde ouverte en ce moment. Chaque réponse apporte un numéro nouveau : plus aucune requête pour rien.

Après une trentaine de secondes, demandez les statistiques :

```bash
curl http://localhost:3060/stats
```

Le compteur `long-polling` vaut environ le tiers du nombre de secondes :

```json
{"polling":0,"long-polling":11,"sse":0,"websocket":0}
```

> 🧪 **Arrêter le guichet pendant une attente.** Dans le terminal **Serveur**, arrêtez le serveur (Ctrl+C) pendant que la page est ouverte : la requête en attente échoue (`(failed)` dans l'onglet Network), la console de la page affiche `Failed to fetch`, et la page **ne réessaie pas** : la fonction `wait` s'est arrêtée sur l'erreur. Relancez le serveur : la page reste figée tant que vous ne la rechargez pas. Le long polling écrit à la main doit tout prévoir, reconnexion comprise. Gardez cette observation pour l'étape suivante.

> ⚖️ **Ce que coûte une requête ouverte.** Elle ne consomme presque rien côté Node.js : une réponse en attente n'est qu'un objet en mémoire, et la boucle d'événements continue de servir les autres requêtes. Mais chaque réponse apporte toujours tous les en-têtes HTTP, et chaque nouveau numéro coûte un aller-retour : la page n'apprend le numéro suivant qu'après avoir relancé sa question.

Fermez l'onglet de la page avant de passer à la suite.
