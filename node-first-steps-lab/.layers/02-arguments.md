---
title: "02 - Lire les arguments de la commande"
description: "Afficher process.argv pour voir ce que Node reçoit, puis écrire salut.js : il salue la personne nommée dans la commande, et s'arrête avec un message et le code 1 si le nom manque"
---

Un script devient utile quand on peut lui dire sur quoi travailler : un nom, un fichier, un numéro. Ces informations se tapent après le nom du script, dans la commande : ce sont les **arguments**. Node.js les range dans le tableau **`process.argv`**.

## 02.1 - Voir ce que contient process.argv

Cette section est un **support**. La commande écrit un script d'une ligne, `argv.js`, qui affiche le tableau, puis le lance avec deux arguments :

```exec
cd ~/byte-layers/node/first-steps && echo 'console.log(process.argv);' > argv.js && node argv.js Léa Martin
```

> 🔍 **Comprendre la commande.** `echo '…' > argv.js` écrit le texte entre apostrophes dans le fichier `argv.js`, qu'il crée ou remplace : `>` envoie dans un fichier ce que la commande aurait affiché. Les `&&` enchaînent les trois commandes, chacune seulement si la précédente a réussi.

Node.js affiche un tableau de quatre chaînes :

```text
[
  '/Users/vous/.nvm/versions/node/v24.18.0/bin/node',
  '/Users/vous/byte-layers/node/first-steps/argv.js',
  'Léa',
  'Martin'
]
```

| Case | Ce qu'elle contient |
|---|---|
| `process.argv[0]` | le chemin du programme `node` lui-même |
| `process.argv[1]` | le chemin complet du script |
| `process.argv[2]`, `[3]`… | les arguments, dans l'ordre où vous les avez tapés |

Les arguments commencent donc à la case 2. Ce sont toujours des **chaînes** : `node argv.js 42` range `'42'`, un texte, pas un nombre. Un argument qui contient une espace se met entre guillemets : `node argv.js "Le Nom du vent"` donne une seule case.

## 02.2 - Écrire salut.js

<!-- goal: implement, run -->

Cette section est un **objectif**. Un script en ligne de commande doit aussi refuser une commande incomplète, et le dire clairement : un message d'erreur, et un **code de sortie** différent de 0. Le code de sortie est le nombre qu'un programme rend au terminal en s'arrêtant : 0 veut dire « tout s'est bien passé », tout autre nombre veut dire « échec ». Les outils qui enchaînent des commandes (`&&`, npm, une intégration continue) s'arrêtent sur un code non nul.

🚧 **À écrire** : créez `salut.js`. Il respecte ces critères :

- `node salut.js Léa Martin` affiche `Bonjour Léa Martin !` ;
- avec moins de deux arguments, il affiche `Usage : node salut.js <prénom> <nom>` sur la **sortie d'erreur**, avec `console.error`, et s'arrête avec le code de sortie **1** ;
- il ne garde que les arguments, sans les deux premières cases de `process.argv`.

> 📖 [`process.argv` (doc Node.js)](https://nodejs.org/docs/latest-v24.x/api/process.html#processargv) · [`process.exit()`](https://nodejs.org/docs/latest-v24.x/api/process.html#processexitcode) · [`Array.prototype.slice()` (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Array/slice#syntaxe)

```hint
`slice` rend une copie d'un tableau à partir d'une case : à partir de laquelle commencent les arguments, d'après le tableau de la section 02.1 ? Pour refuser une commande incomplète, il faut deux instructions : écrire le message sur la sortie d'erreur, puis arrêter le script avec le bon code.
```

```verify
cd ~/byte-layers/node/first-steps 2>/dev/null || { echo "Le dossier ~/byte-layers/node/first-steps n'existe pas : lancez l'étape 01."; exit 1; }
[ -f salut.js ] || { echo "Il n'y a pas de salut.js dans ~/byte-layers/node/first-steps."; exit 1; }
OUT=$(node salut.js Léa Martin 2>&1) || { echo "node salut.js Léa Martin s'arrête sur une erreur :"; echo "$OUT" | head -5; exit 1; }
[ "$OUT" = "Bonjour Léa Martin !" ] || { echo "node salut.js Léa Martin doit afficher « Bonjour Léa Martin ! », il affiche : $OUT"; exit 1; }
OUT=$(node salut.js Karim Benali 2>&1)
[ "$OUT" = "Bonjour Karim Benali !" ] || { echo "Avec d'autres noms, node salut.js Karim Benali doit afficher « Bonjour Karim Benali ! », il affiche : $OUT"; exit 1; }
node salut.js Léa >/dev/null 2>&1; CODE=$?
[ "$CODE" = "1" ] || { echo "Avec un seul argument, salut.js doit s'arrêter avec le code 1 (process.exit(1)) ; code obtenu : $CODE."; exit 1; }
ERR=$(node salut.js 2>&1 >/dev/null)
echo "$ERR" | grep -q "Usage" || { echo "Sans argument, le message « Usage : … » doit partir sur la sortie d'erreur, avec console.error."; exit 1; }
echo "salut.js salue avec les deux arguments, et refuse une commande incomplète avec le code 1."
```

````solution
`salut.js` :

```javascript
const args = process.argv.slice(2);

if (args.length < 2) {
  console.error("Usage : node salut.js <prénom> <nom>");
  process.exit(1);
}

const prenom = args[0];
const nom = args[1];
console.log(`Bonjour ${prenom} ${nom} !`);
```

La même chose, écrite depuis le terminal :

```bash
cat > ~/byte-layers/node/first-steps/salut.js <<'EOF'
const args = process.argv.slice(2);

if (args.length < 2) {
  console.error("Usage : node salut.js <prénom> <nom>");
  process.exit(1);
}

const prenom = args[0];
const nom = args[1];
console.log(`Bonjour ${prenom} ${nom} !`);
EOF
```

Les accents graves `` ` `` délimitent un **gabarit** (*template literal*) : `${prenom}` y est remplacé par la valeur de la variable.
````

## 02.3 - 🧪 Expérience : le code de sortie

Lancez le script sans argument, puis affichez le code de sortie de la dernière commande, que le terminal garde dans `$?`. Ce bloc n'a pas de bouton ▶, parce que la première commande échoue exprès :

```bash
cd ~/byte-layers/node/first-steps
node salut.js
echo $?
```

Le terminal affiche le message d'usage, puis `1` :

```text
Usage : node salut.js <prénom> <nom>
1
```

Relancez avec deux arguments, puis `echo $?` : le code vaut `0`. Essayez enfin `node salut.js && echo "suite"` : `suite` ne s'affiche pas, parce que `&&` ne lance la commande suivante qu'après un code 0.
