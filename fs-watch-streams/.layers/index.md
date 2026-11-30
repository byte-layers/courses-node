---
title: "Surveiller un dossier et lire un gros fichier avec Node"
description: "Deux gestes des outils qui traitent des fichiers : être prévenu quand un fichier arrive dans un dossier, avec fs.watch et ses événements en double, puis lire un export de plusieurs millions de lignes ligne à ligne, avec un flux et readline, au lieu de le charger en entier en mémoire."
tags:
  - bit
  - nodejs
  - fs
  - streams
difficulty: beginner
duration: 15
requires: "0.9.0"
contract:
  goal: "Surveiller un dossier et lire un gros fichier ligne à ligne sans tout charger en mémoire."
  level: beginner
  profile: [learner]
  knows: ["lire et écrire un fichier avec node:fs", "async et await", "les chemins avec node:path"]
  subject: ["fs.watch", "événement rename", "minuterie (setTimeout, clearTimeout)", "readFileSync", "mémoire d'un processus", "flux (stream)", "createReadStream", "readline", "for await"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un outil qui prépare des données travaille souvent sur des fichiers qu'il ne choisit pas : ils arrivent dans un dossier, déposés par un autre programme, et certains sont gros. Vous saurez être prévenu quand un fichier arrive, avec `fs.watch`, sans le traiter deux fois, puis lire un fichier de plusieurs millions de lignes une ligne à la fois, avec un **flux** et `readline`, sans le charger en entier.

**Prérequis** : [Lire et écrire des fichiers, les chemins](https://byte-layers.com/fr/bits/node-fs-paths) et [La boucle d'événements, async et await](https://byte-layers.com/fr/bits/node-async).

# Surveiller un dossier et lire un gros fichier

Les exemples viennent d'un même cas : des bibliothèques déposent leurs exports d'emprunts, en CSV, dans un dossier `inbox/`, et un programme Node les traite. Les sorties et les mesures ont été relevées sous macOS, avec Node 24, le 30 novembre 2026.

## `fs.watch` : être prévenu quand un dossier change

Un programme qui traite les fichiers d'un dossier doit savoir quand un fichier arrive, sans relire le dossier en boucle. **`fs.watch(dossier, fonction)`** appelle la fonction à chaque changement dans le dossier. La fonction reçoit deux valeurs : le type d'événement et le nom du fichier concerné. Le type vaut `rename` quand un fichier apparaît, disparaît ou change de nom, et `change` quand son contenu change.

```javascript
import { watch } from "node:fs";

watch("inbox", (event, name) => console.log(event, name));
console.log("Surveille inbox/");
```

Un événement part du dossier : le système d'exploitation prévient Node, qui appelle la fonction.

```scene
lesson: assets/watch.scene.json
step: watch
```

Le programme ne s'arrête plus : tant qu'une surveillance est ouverte, Node attend des événements (Ctrl+C pour l'arrêter). Copier `a.csv` dans `inbox/`, puis y ajouter une ligne, affiche sous macOS `rename a.csv`, deux fois : la modification, elle aussi, arrive comme un `rename`. La documentation de Node prévient que `fs.watch` ne se comporte pas de la même façon sur tous les systèmes : on ne se fie donc ni au type d'événement, ni à leur nombre.

## Un fichier, deux événements

Deux fichiers copiés l'un après l'autre, `c.csv` puis `d.csv`, donnent trois événements, relevés avec leur heure en millisecondes :

```text
2322 ms rename c.csv
2322 ms rename d.csv
2373 ms rename d.csv
```

Le fichier `d.csv` est annoncé deux fois, à 51 ms d'écart.

```scene
lesson: assets/watch.scene.json
step: twice
```

Un programme qui lit le fichier à chaque appel traite `d.csv` deux fois. Le remède courant : à chaque événement, relancer une courte **minuterie** pour ce nom de fichier (`clearTimeout` puis `setTimeout`), et ne lire le fichier que lorsqu'elle va au bout, après 200 ms sans nouvel événement. On vérifie aussi que le fichier existe encore : une suppression prévient de la même façon.

```javascript
const pending = new Map();
watch("inbox", (event, name) => {
  if (!name?.endsWith(".csv")) return;
  clearTimeout(pending.get(name));
  pending.set(name, setTimeout(() => {
    pending.delete(name);
    const path = join("inbox", name);
    if (existsSync(path)) handle(path);
  }, 200));
});
```

`pending` garde une minuterie par nom de fichier ; `handle` est la fonction qui traite le fichier. Pour ne pas relire un fichier déjà traité, on le déplace ensuite dans un sous-dossier, par exemple `inbox/done/`.

> 💡 **Remarque.** La bibliothèque npm chokidar enrobe `fs.watch` et règle ces écarts entre systèmes ; pour un seul dossier, la minuterie suffit.

## Tout charger en mémoire : `readFileSync` sur 78 Mo

Un export de 2 millions de lignes pèse 78 Mo. Le lire comme un petit fichier, puis compter les emprunts de *Dune*, fonctionne :

```javascript
import { readFileSync } from "node:fs";

const lines = readFileSync("emprunts.csv", "utf8").split("\n");
let dune = 0;
for (const line of lines) if (line.startsWith("Dune,")) dune++;
console.log(`${dune} emprunts de Dune`);
console.log(`mémoire : ${Math.round(process.memoryUsage().rss / 1e6)} Mo`);
```

Tout le fichier s'accumule alors dans la mémoire du programme.

```scene
lesson: assets/watch.scene.json
step: memory
```

Le programme affiche `500000 emprunts de Dune` et `mémoire : 574 Mo`, contre 44 Mo pour un Node qui ne fait rien. Au texte entier s'ajoute, en même temps, un tableau de 2 millions de chaînes. `process.memoryUsage().rss` donne la mémoire occupée par le processus. Avec la mémoire limitée à 64 Mo (`node --max-old-space-size=64`), la même lecture s'arrête sur `FATAL ERROR: Reached heap limit Allocation failed - JavaScript heap out of memory`. Sans limite, un fichier plus gros finit aussi par échouer, autrement : une chaîne JavaScript ne dépasse pas environ 536 millions de caractères, et `readFileSync(…, "utf8")` sur un fichier plus grand lève l'erreur `ERR_STRING_TOO_LONG`.

## Ligne à ligne : un flux et `readline`

Pour que la mémoire ne dépende plus de la taille du fichier, il faut n'en garder qu'une ligne à la fois. Un **flux** (*stream*) lit un fichier par **morceaux**, 64 Ko par 64 Ko pour `createReadStream`, et le module **`readline`** découpe ces morceaux en lignes :

```javascript
import { createReadStream } from "node:fs";
import { createInterface } from "node:readline";

const lines = createInterface({ input: createReadStream("emprunts.csv"), crlfDelay: Infinity });
let dune = 0;
for await (const line of lines) if (line.startsWith("Dune,")) dune++;
console.log(`${dune} emprunts de Dune`);
console.log(`mémoire : ${Math.round(process.memoryUsage().rss / 1e6)} Mo`);
```

Une boucle **`for await`** reçoit ensuite ces lignes une à la fois.

```scene
lesson: assets/watch.scene.json
step: lines
```

Même résultat, `500000 emprunts de Dune`, et `mémoire : 73 Mo` ; avec la limite de 64 Mo, il passe aussi. Chaque ligne est traitée puis oubliée. `crlfDelay: Infinity` fait compter une fin de ligne Windows (`\r\n`) comme une seule. Le temps reste du même ordre, 0,26 s contre 0,24 s ici : on ne gagne pas en vitesse, on gagne la possibilité de lire n'importe quelle taille.

> 📖 [`fs.watch` et ses limites](https://nodejs.org/api/fs.html#fswatchfilename-options-listener) · [`fs.createReadStream`](https://nodejs.org/api/fs.html#fscreatereadstreampath-options) · [Lire un fichier ligne à ligne avec `readline`](https://nodejs.org/api/readline.html#example-read-file-stream-line-by-line) · [`process.memoryUsage`](https://nodejs.org/api/process.html#processmemoryusage)

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "Surveiller un dossier et lire un gros fichier"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Un programme traite chaque fichier dès que fs.watch l'annonce. Un CSV copié dans le dossier est traité deux fois. Pourquoi ?"
    answers:
      - "Parce que la copie crée deux fichiers"
      - "Parce que fs.watch peut prévenir plusieurs fois pour un même fichier"
      - "Parce que fs.watch surveille aussi les sous-dossiers"
    correct: 2
    explanation: "fs.watch dépend du système d'exploitation et peut émettre plusieurs événements pour un seul fichier. Une minuterie par nom, relancée à chaque événement, fait attendre le calme avant de lire."
  - prompt: "Sous macOS, on ajoute une ligne à un fichier surveillé. Quel type d'événement fs.watch annonce-t-il ?"
    answers:
      - "change, toujours"
      - "rename : sur ce système, une modification arrive aussi comme rename"
      - "Aucun : seules les créations sont annoncées"
    correct: 2
    explanation: "Relevé sous macOS : la modification est annoncée comme rename. On ne se fie donc pas au type d'événement pour décider quoi faire."
  - prompt: "Pourquoi lire un fichier de 78 Mo avec un flux et readline plutôt qu'avec readFileSync ?"
    answers:
      - "Parce que c'est plusieurs fois plus rapide"
      - "Parce qu'une seule ligne est en mémoire à la fois : la mémoire ne dépend plus de la taille du fichier"
      - "Parce que readFileSync ne sait pas lire les fichiers CSV"
    correct: 2
    explanation: "Mesuré : 574 Mo avec readFileSync et split, 73 Mo avec readline, pour un temps proche. Le flux permet de lire un fichier plus gros que la mémoire disponible."
```

## Récap

- **`fs.watch`** prévient à chaque changement dans un dossier, avec un type d'événement (`rename`, `change`) et un nom de fichier ; son comportement dépend du système.
- Un même fichier peut être annoncé **plusieurs fois** : une **minuterie** par nom, relancée à chaque événement, fait attendre le calme ; on vérifie que le fichier existe, puis on le déplace une fois traité.
- **`readFileSync`** met tout le fichier en mémoire : 574 Mo pour un export de 78 Mo.
- Un **flux** (`createReadStream`) et **`readline`** donnent une ligne à la fois dans une boucle **`for await`** : 73 Mo, quelle que soit la taille du fichier.

Pour surveiller un vrai dossier d'arrivée et y brancher d'autres modules : le challenge [Un dossier d'arrivée qui enrichit les livres tout seul](https://byte-layers.com/fr/challenges/book-inbox-watcher).

```ack
J'ai compris
```
