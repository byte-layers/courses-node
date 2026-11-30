---
title: "04 - Les Server-Sent Events : un flux qui ne se ferme pas"
description: "Vous écrivez la page qui ouvre un flux avec EventSource, puis la route GET /events qui répond en text/event-stream et y écrit chaque nouveau numéro sans jamais finir la réponse. Puis vous lisez le flux avec curl, vous voyez une seule requête dans l'onglet Réseau, et vous regardez EventSource se reconnecter seul."
---

Le long polling répond une fois, puis attend la question suivante. Et si le serveur **ne finissait jamais sa réponse** ? Il enverrait l'en-tête, puis écrirait un morceau à chaque nouveau numéro, dans la même réponse, sans appeler `res.end`. C'est le principe des **Server-Sent Events** (SSE), des « événements envoyés par le serveur » : un **flux** dans un seul sens, du serveur vers la page, sur une requête HTTP ordinaire.

## 04.1 - La page qui écoute le flux

<!-- goal: implement -->

Côté page, le navigateur fait presque tout le travail : **`new EventSource(adresse)`** ouvre la requête, lit le flux au fil de l'eau, et appelle la fonction rangée dans sa propriété **`onmessage`** pour chaque message, avec son texte dans **`event.data`**. Pas de boucle ni de minuteur : la page ne demande qu'une fois.

🚧 **À écrire** : créez dans le dossier `~/byte-layers/node/realtime/public` le fichier **sse.html**, avec le contenu suivant, et complétez les `TODO` du `<script>`.

```html
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Guichet : Server-Sent Events</title>
  <link rel="icon" href="data:,">
  <style>
    body { font-family: system-ui, sans-serif; text-align: center; margin-top: 4rem; }
    #number { font-size: 6rem; font-weight: bold; }
  </style>
</head>
<body>
  <h1>Numéro appelé</h1>
  <p id="number">…</p>
  <p>Server-Sent Events : un flux</p>
  <script>
    const display = document.querySelector("#number");

    // TODO : ouvrir le flux "/events" avec new EventSource(…), et, à chaque
    //        message (sa propriété onmessage), écrire event.data dans
    //        display.textContent
  </script>
</body>
</html>
```

Le reste de la page est celui des étapes précédentes.

📖 [`EventSource`](https://developer.mozilla.org/fr/docs/Web/API/EventSource) · [son événement `message`](https://developer.mozilla.org/fr/docs/Web/API/EventSource/message_event) (MDN).

```hint
`const source = new EventSource("/events");`, puis `source.onmessage = (event) => { display.textContent = event.data; };`.
```

Le contrôle suivant relit le `<script>` de la page : sa syntaxe, l'ouverture du flux `/events` et l'affichage de chaque message.

```verify
F=~/byte-layers/node/realtime/public/sse.html
[ -f "$F" ] || { echo "Il n'y a pas de $F : créez la page avec le contenu ci-dessus."; exit 1; }
JS=$(mktemp).mjs
sed -n '/<script>/,/<\/script>/p' "$F" | sed '1d;$d' > "$JS"
[ -s "$JS" ] || { echo "La page n'a pas de <script> : gardez la balise du squelette."; exit 1; }
node --check "$JS" 2>/dev/null || { echo "Le <script> de sse.html contient une erreur de syntaxe :"; node --check "$JS" 2>&1 | grep -m1 Error; exit 1; }
grep -q 'TODO' "$F" && { echo "Il reste un TODO dans sse.html : complétez-le, puis effacez le commentaire."; exit 1; }
grep -Eq "new EventSource\(\s*[\"'\`]/events[\"'\`]" "$JS" || { echo "Le script n'ouvre pas le flux : new EventSource(\"/events\")."; exit 1; }
grep -Eq "onmessage|addEventListener\(\s*[\"']message" "$JS" || { echo "Le script n'écoute pas les messages du flux : source.onmessage = (event) => …"; exit 1; }
grep -Eq 'textContent\s*=.*\.data' "$JS" || { echo "Le script n'affiche pas le texte du message : display.textContent = event.data."; exit 1; }
echo "La page ouvre le flux /events et affiche chaque message."
```

````solution
`~/byte-layers/node/realtime/public/sse.html`, le `<script>` :

```html
  <script>
    const display = document.querySelector("#number");

    const source = new EventSource("/events");
    source.onmessage = (event) => {
      display.textContent = event.data;
    };
  </script>
```

La page complète, écrite par une commande :

```bash
cat > ~/byte-layers/node/realtime/public/sse.html <<'EOF'
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Guichet : Server-Sent Events</title>
  <link rel="icon" href="data:,">
  <style>
    body { font-family: system-ui, sans-serif; text-align: center; margin-top: 4rem; }
    #number { font-size: 6rem; font-weight: bold; }
  </style>
</head>
<body>
  <h1>Numéro appelé</h1>
  <p id="number">…</p>
  <p>Server-Sent Events : un flux</p>
  <script>
    const display = document.querySelector("#number");

    const source = new EventSource("/events");
    source.onmessage = (event) => {
      display.textContent = event.data;
    };
  </script>
</body>
</html>
EOF
```
````

## 04.2 - Écrire chaque numéro dans une réponse qui ne finit pas

<!-- goal: implement -->

Le flux a un format texte simple, `text/event-stream` : chaque message est une ligne `data: …`, et une **ligne vide** termine le message. Le guichet enverra donc :

```text
data: 7

data: 8

```

Côté Node.js, deux méthodes de la réponse suffisent : **`res.writeHead`** envoie le statut et les en-têtes tout de suite, et **`res.write`** envoie un morceau du corps sans terminer la réponse. Tant que personne n'appelle `res.end`, la connexion reste ouverte.

| En-tête | Valeur | Pourquoi |
|---|---|---|
| `Content-Type` | `text/event-stream` | annonce un flux d'événements : c'est ce qu'`EventSource` exige |
| `Cache-Control` | `no-cache` | un intermédiaire ne doit pas garder ce flux en cache |

🚧 **À écrire** : remplacez le contenu de `sse.js` par le squelette suivant, et complétez les `TODO`.

```js
import { counter } from './counter.js';

export function events(req, res) {
  // TODO : res.writeHead(200, …) avec les deux en-têtes du tableau
  // TODO : envoyer le numéro actuel tout de suite, avec res.write(…) :
  //        `data: ${…}` suivi de deux retours à la ligne (\n\n)
  // TODO : à chaque nouveau numéro (counter.onChange), le même message,
  //        et garder la fonction de désabonnement qu'il rend
  // TODO : sur l'événement 'close' de req, se désabonner
}
```

Il n'y a pas de `res.end` : c'est le client qui fermera, en quittant la page.

📖 [Le format du flux : *Event stream format* (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events#event_stream_format) · [`response.write`](https://nodejs.org/api/http.html#responsewritechunk-encoding-callback) (documentation de Node.js).

```hint
`res.write(`data: ${counter.number}\n\n`)` envoie un message. Pour l'abonnement : `const stop = counter.onChange((number) => res.write(…));`, puis `req.on('close', stop);`.
```

Le contrôle suivant démarre votre serveur sur le port 3069 avec un numéro qui avance toutes les 300 ms, lit le flux `/events` pendant une seconde et demie, et attend son en-tête et plusieurs messages `data:` qui se suivent. Puis il ferme le flux, et demande à `/subscribers` s'il reste un abonné au compteur :

```verify
D=~/byte-layers/node/realtime
cd "$D" 2>/dev/null || { echo "Le dossier $D n'existe pas : reprenez l'étape 01."; exit 1; }
LOG=$(mktemp)
PORT=3069 TICK_MS=300 node server.js > "$LOG" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null' EXIT
for i in $(seq 1 25); do curl -s -o /dev/null http://localhost:3069/stats && break; sleep 0.2; done
curl -s -o /dev/null http://localhost:3069/stats || { echo "Votre serveur ne démarre pas :"; tail -5 "$LOG"; exit 1; }
HEAD=$(mktemp); OUT=$(mktemp)
curl -s -N -m 1.5 -D "$HEAD" http://localhost:3069/events > "$OUT"
BODY=$(cat "$OUT")
grep -qi '^content-type: text/event-stream' "$HEAD" || { echo "GET /events doit répondre avec l'en-tête Content-Type: text/event-stream ; reçu :"; grep -i '^content-type' "$HEAD"; head -1 "$HEAD"; exit 1; }
N=$(printf '%s\n' "$BODY" | grep -c '^data: [0-9]')
[ "$N" -ge 3 ] || { echo "En 1,5 s, le flux n'a apporté que $N message(s) « data: <numéro> » ; attendu : au moins 3. Reçu :"; printf '%s\n' "$BODY" | head -5; exit 1; }
printf '%s\n' "$BODY" | grep '^data:' | awk '{ if (NR > 1 && $2 != prev + 1) bad = 1; prev = $2 } END { exit bad }' || { echo "Les numéros du flux ne se suivent pas :"; printf '%s\n' "$BODY" | grep '^data:' | head -5; exit 1; }
sleep 0.3
AFTER=$(curl -s http://localhost:3069/subscribers)
case "$AFTER" in *'"subscribers":0'*) ;; *) echo "Le client a fermé le flux, mais le compteur garde un abonné ($AFTER) : sur req.on('close', …), appelez la fonction de désabonnement."; exit 1;; esac
echo "GET /events répond en text/event-stream, y écrit chaque numéro ($N messages en 1,5 s), et se désabonne quand le client ferme."
```

````solution
`sse.js` :

```js
import { counter } from './counter.js';

export function events(req, res) {
  res.writeHead(200, {
    'Content-Type': 'text/event-stream',
    'Cache-Control': 'no-cache',
  });
  res.write(`data: ${counter.number}\n\n`);
  const stop = counter.onChange((number) => res.write(`data: ${number}\n\n`));
  req.on('close', stop);
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/node/realtime/sse.js <<'EOF'
import { counter } from './counter.js';

export function events(req, res) {
  res.writeHead(200, {
    'Content-Type': 'text/event-stream',
    'Cache-Control': 'no-cache',
  });
  res.write(`data: ${counter.number}\n\n`);
  const stop = counter.onChange((number) => res.write(`data: ${number}\n\n`));
  req.on('close', stop);
}
EOF
```
````

## 04.3 - Lire le flux avec curl, puis dans l'onglet Réseau

<!-- goal: run, observe -->

Un flux SSE n'est que du texte : `curl` le lit comme n'importe quelle réponse. L'option **`-N`** désactive la mise en mémoire tampon de `curl`, pour afficher chaque morceau dès qu'il arrive. Dans le premier terminal :

```bash
curl -N http://localhost:3060/events
```

Un message `data:` s'affiche toutes les trois secondes, et la commande ne rend pas la main : la réponse ne finit jamais. Arrêtez-la avec Ctrl+C.

```text
data: 41

data: 42

data: 43

```

Ouvrez maintenant http://localhost:3060/sse.html et l'onglet **Network**. Cliquez la ligne `events`, puis l'onglet **EventStream** :

```gallery
- src: assets/04-sse-network.png
  caption: "L'onglet Network : une seule requête events, de type eventsource, toujours en cours"
- src: assets/04-sse-eventstream.png
  caption: "L'onglet EventStream de la requête events : un message par numéro, avec son heure d'arrivée"
```

Une **seule** ligne, de type `eventsource`, et elle ne se termine pas. Tous les numéros arrivent par elle : l'onglet EventStream en ajoute un toutes les trois secondes.

> 🧪 **Arrêter le guichet pendant le flux.** Dans le terminal **Serveur**, arrêtez le serveur (Ctrl+C), attendez quelques secondes, puis relancez-le avec la même commande `node --watch server.js`. Cette fois, la page se remet à jour **toute seule** : l'onglet Network montre des requêtes `events` en échec, puis une nouvelle qui reste ouverte. C'est `EventSource` qui se reconnecte, de lui-même, au bout de quelques secondes : rien à écrire, contrairement au long polling de l'étape 03.

Demandez maintenant les statistiques. Le serveur vient d'être relancé, et ses compteurs repartent de zéro à chaque redémarrage : `sse` vaut **1**, la seule requête de reconnexion, même après une minute sur la page. Une requête SSE par ouverture de page, plus une par reconnexion :

```bash
curl http://localhost:3060/stats
```

> ⚖️ **Un seul sens, et une limite de connexions.** Le flux ne va que du serveur vers la page : pour envoyer quelque chose, la page fait une requête à part (`fetch` en `POST`). Et en HTTP/1.1, un navigateur n'ouvre que six connexions à la fois vers un même serveur : chaque onglet ouvert sur un flux en garde une. En HTTP/2, les flux partagent une seule connexion, et la limite disparaît.

Fermez l'onglet de la page avant de passer à la suite.
