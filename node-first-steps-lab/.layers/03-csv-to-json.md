---
title: "03 - Convertir un CSV d'emprunts en JSON"
description: "Créer data/emprunts.csv, puis écrire convertir.js : lire le CSV avec node:fs, en faire un tableau d'objets, l'écrire dans data/emprunts.json, avec un chemin construit depuis import.meta.dirname qui marche d'où qu'on lance le script"
---

La bibliothèque tient ses emprunts dans un tableur, exporté en **CSV** (*Comma-Separated Values*) : une ligne par emprunt, les colonnes séparées par des virgules, et une première ligne d'en-têtes. Le site de la bibliothèque, lui, attend du **JSON**, un tableau d'objets. Vous écrivez le script qui fait la conversion.

## 03.1 - Créer le fichier d'emprunts

Cette section est un **support**. La commande crée le dossier `data` du projet et y écrit `emprunts.csv` :

```exec
cd ~/byte-layers/node/first-steps && mkdir -p data && printf 'livre,lecteur,jours\nDune,Karim,21\nFondation,Léa,5\nLes Fourmis,Tomas,14\nLe Nom du vent,Amina,-3\nChroniques martiennes,Léa,-12\n' > data/emprunts.csv
```

> 🔍 **Comprendre la commande.** `printf '…'` affiche le texte entre apostrophes, et y remplace chaque **`\n`** par un retour à la ligne : le texte d'une seule ligne de commande devient un fichier de six lignes. `> data/emprunts.csv` envoie ce texte dans le fichier, au lieu de l'afficher.

Affichez ensuite le fichier avec **`cat`**, qui écrit le contenu d'un fichier dans le terminal :

```exec
cd ~/byte-layers/node/first-steps && cat data/emprunts.csv
```

Le fichier contient une ligne d'en-têtes et cinq emprunts :

```text
livre,lecteur,jours
Dune,Karim,21
Fondation,Léa,5
Les Fourmis,Tomas,14
Le Nom du vent,Amina,-3
Chroniques martiennes,Léa,-12
```

`jours` est le nombre de jours restants avant le retour du livre ; un nombre négatif veut dire que l'emprunt est en retard. Comme la plupart des fichiers texte, celui-ci finit par un retour à la ligne.

## 03.2 - Écrire convertir.js

<!-- goal: implement, run -->

Cette section est un **objectif**. Le module **`node:fs`** (*file system*) lit et écrit les fichiers : `readFileSync(chemin, "utf8")` rend le contenu en texte, `writeFileSync(chemin, texte)` crée ou remplace un fichier.

Le piège est le chemin : `"data/emprunts.csv"` est **relatif**, et Node.js le complète avec le dossier **du terminal**, pas celui du script. Que se passe-t-il quand on lance un script de lecture depuis le dossier personnel ?

```scene
lesson: assets/cwd.scene.json
step: cwd
```

Lancé depuis un autre dossier, le script ne trouve pas son fichier. **`import.meta.dirname`** donne le dossier du script lui-même, et **`path.join`** y colle la suite du chemin : le chemin part alors du script, d'où qu'on le lance.

🚧 **À écrire** : créez `convertir.js`. Il respecte ces critères :

- il lit `data/emprunts.csv` et écrit `data/emprunts.json`, deux chemins construits avec `path.join(import.meta.dirname, …)` ;
- `emprunts.json` contient un **tableau de cinq objets**, un par emprunt, avec les clés `livre`, `lecteur` et `jours` ; la ligne d'en-têtes n'est pas un emprunt ;
- `jours` est un **nombre** (`21`, pas `"21"`) ;
- le JSON est indenté de deux espaces, pour se relire à l'œil ;
- le script affiche `5 emprunts écrits dans data/emprunts.json`, avec le nombre calculé ;
- il marche aussi lancé depuis un autre dossier : `node ~/byte-layers/node/first-steps/convertir.js`.

> 📖 [`readFileSync` (doc Node.js)](https://nodejs.org/docs/latest-v24.x/api/fs.html#fsreadfilesyncpath-options) · [`writeFileSync`](https://nodejs.org/docs/latest-v24.x/api/fs.html#fswritefilesyncfile-data-options) · [`import.meta.dirname`](https://nodejs.org/docs/latest-v24.x/api/esm.html#importmetadirname) · [`path.join`](https://nodejs.org/docs/latest-v24.x/api/path.html#pathjoinpaths) · [`JSON.stringify` (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/JSON/stringify#syntaxe)

```hint
`split` découpe un texte selon un séparateur : d'abord en lignes, puis chaque ligne en colonnes. Deux pièges vous attendent : le fichier finit par un retour à la ligne, donc la dernière « ligne » est vide, et la première ligne contient les en-têtes. `Number` transforme un texte en nombre, et `JSON.stringify` a un troisième paramètre pour l'indentation.
```

```verify
cd ~/byte-layers/node/first-steps 2>/dev/null || { echo "Le dossier ~/byte-layers/node/first-steps n'existe pas : lancez l'étape 01."; exit 1; }
[ -f data/emprunts.csv ] || { echo "Il manque data/emprunts.csv : lancez la section 03.1."; exit 1; }
[ -f convertir.js ] || { echo "Il n'y a pas de convertir.js dans ~/byte-layers/node/first-steps."; exit 1; }
grep -q "import.meta.dirname" convertir.js || { echo "convertir.js doit construire ses chemins avec import.meta.dirname."; exit 1; }
rm -f data/emprunts.json
OUT=$(cd / && node ~/byte-layers/node/first-steps/convertir.js 2>&1) || { echo "Lancé depuis un autre dossier (/), convertir.js s'arrête sur une erreur :"; echo "$OUT" | head -4; exit 1; }
echo "$OUT" | grep -q "^5 emprunts écrits dans data/emprunts.json" || { echo "Le script doit afficher « 5 emprunts écrits dans data/emprunts.json » ; il affiche : $OUT"; exit 1; }
[ -f data/emprunts.json ] || { echo "Lancé depuis /, convertir.js n'a pas écrit data/emprunts.json dans le dossier du projet."; exit 1; }
cp data/emprunts.csv data/.emprunts.csv.verif
printf 'Hypérion,Karim,9\n' >> data/emprunts.csv
SIX=$(node convertir.js 2>&1)
mv data/.emprunts.csv.verif data/emprunts.csv
echo "$SIX" | grep -q "^6 emprunts écrits" || { echo "Avec une ligne de plus dans le CSV, le script doit annoncer 6 emprunts : le nombre doit être calculé (emprunts.length), pas écrit en dur. Il affiche : $SIX"; exit 1; }
node convertir.js >/dev/null 2>&1
node -e '
const fs = require("node:fs");
const texte = fs.readFileSync("data/emprunts.json", "utf8");
let d;
try { d = JSON.parse(texte); } catch (e) { console.log("data/emprunts.json n'"'"'est pas un JSON valide : " + e.message); process.exit(1); }
if (!Array.isArray(d)) { console.log("data/emprunts.json doit contenir un tableau."); process.exit(1); }
if (d.length !== 5) { console.log("data/emprunts.json doit contenir 5 emprunts, il en contient " + d.length + " (ligne d'"'"'en-têtes, ou ligne vide finale ?)."); process.exit(1); }
const p = d[0];
if (p.livre !== "Dune" || p.lecteur !== "Karim") { console.log("Le premier emprunt doit être { livre: \"Dune\", lecteur: \"Karim\", … } ; il vaut " + JSON.stringify(p)); process.exit(1); }
if (typeof p.jours !== "number" || d[4].jours !== -12) { console.log("jours doit être un nombre (21, pas \"21\") : utilisez Number(…)."); process.exit(1); }
if (!texte.includes("\n  {")) { console.log("Le JSON doit être indenté de deux espaces : JSON.stringify(emprunts, null, 2)."); process.exit(1); }
' || exit 1
echo "convertir.js écrit les 5 emprunts en JSON, et marche lancé depuis un autre dossier."
```

````solution
`convertir.js` :

```javascript
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";

const source = path.join(import.meta.dirname, "data", "emprunts.csv");
const cible = path.join(import.meta.dirname, "data", "emprunts.json");

const texte = readFileSync(source, "utf8");
const lignes = texte.split("\n").filter((ligne) => ligne !== "");

const emprunts = [];
for (const ligne of lignes.slice(1)) {
  const colonnes = ligne.split(",");
  emprunts.push({
    livre: colonnes[0],
    lecteur: colonnes[1],
    jours: Number(colonnes[2]),
  });
}

writeFileSync(cible, JSON.stringify(emprunts, null, 2));
console.log(emprunts.length + " emprunts écrits dans data/emprunts.json");
```

La même chose, écrite depuis le terminal :

```bash
cat > ~/byte-layers/node/first-steps/convertir.js <<'EOF'
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";

const source = path.join(import.meta.dirname, "data", "emprunts.csv");
const cible = path.join(import.meta.dirname, "data", "emprunts.json");

const texte = readFileSync(source, "utf8");
const lignes = texte.split("\n").filter((ligne) => ligne !== "");

const emprunts = [];
for (const ligne of lignes.slice(1)) {
  const colonnes = ligne.split(",");
  emprunts.push({
    livre: colonnes[0],
    lecteur: colonnes[1],
    jours: Number(colonnes[2]),
  });
}

writeFileSync(cible, JSON.stringify(emprunts, null, 2));
console.log(emprunts.length + " emprunts écrits dans data/emprunts.json");
EOF
```

Ce découpage par virgules suffit pour ce fichier simple. Un vrai CSV peut contenir une virgule dans une valeur, entre guillemets (`"Paris, France"`) : on prend alors une bibliothèque comme `csv-parse`, qui connaît ces règles.
````

Lancez le convertisseur, puis affichez le début du fichier écrit :

```exec
cd ~/byte-layers/node/first-steps && node convertir.js && head -7 data/emprunts.json
```

Le script annonce les cinq emprunts, et le fichier commence par le premier objet :

```text
5 emprunts écrits dans data/emprunts.json
[
  {
    "livre": "Dune",
    "lecteur": "Karim",
    "jours": 21
  },
```

## 03.3 - 🧪 Expérience : le chemin relatif, lancé d'ailleurs

Pour voir le piège que `import.meta.dirname` évite, remplacez dans `convertir.js` la ligne de `source` par un chemin relatif :

```javascript
const source = "data/emprunts.csv";
```

Lancez le script depuis le dossier du projet : il marche, car le terminal s'y trouve. Lancez-le ensuite depuis votre dossier personnel. Ce bloc n'a pas de bouton ▶, parce qu'il échoue exprès :

```bash
cd ~
node byte-layers/node/first-steps/convertir.js
```

Node.js s'arrête sur une erreur `ENOENT` (*Error NO ENTry* : pas de fichier à ce chemin) :

```text
Error: ENOENT: no such file or directory, open 'data/emprunts.csv'
```

Le script cherche `data/emprunts.csv` dans votre dossier personnel, le dossier du terminal, où il n'existe pas. Remettez la ligne d'origine, avec `path.join(import.meta.dirname, "data", "emprunts.csv")`, et relancez depuis `~` : le script retrouve son fichier.
