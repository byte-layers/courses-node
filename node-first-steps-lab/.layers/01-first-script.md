---
title: "01 - Le projet et un premier script"
description: "Créer le dossier du lab, en faire un projet npm en modules ES, puis écrire bonjour.js : un message, la version de Node, le système et le dossier courant"
---

Un script Node.js est un simple fichier `.js`, qu'on lance avec la commande `node`. Avant d'écrire le premier, vous créez le dossier du lab et vous en faites un **projet npm** : un dossier avec un fichier `package.json`, qui décrit le projet et la façon de lancer ses scripts.

## 01.1 - Créer le dossier et le projet npm

Cette section est un **support**. Créez le dossier du lab et vérifiez la version de Node.js :

```exec
mkdir -p ~/byte-layers/node/first-steps && cd ~/byte-layers/node/first-steps && node --version
```

La commande affiche une version qui commence par `v24`. `mkdir -p` crée le dossier, et ses parents s'ils manquent ; `&&` n'enchaîne la commande suivante que si la précédente a réussi.

Faites-en ensuite un projet npm, en modules ES :

```exec
cd ~/byte-layers/node/first-steps && npm init -y && npm pkg set type=module
```

| Commande | Ce qu'elle fait |
|---|---|
| `npm init -y` | crée `package.json` avec des valeurs par défaut (`-y` répond « oui » à toutes les questions) |
| `npm pkg set type=module` | écrit `"type": "module"` dans `package.json` |

`"type": "module"` dit à Node.js que les fichiers `.js` du projet sont des **modules ES** : ils s'écrivent avec `import` et `export`, la syntaxe moderne, la même que dans le navigateur. Sans cette ligne, npm 11 écrit `"type": "commonjs"`, l'ancienne syntaxe avec `require`. Ouvrez `package.json` dans votre éditeur : la ligne est à la fin.

> 📖 [`npm init` (docs npm)](https://docs.npmjs.com/cli/v11/commands/npm-init#description) · [Le champ `"type"` de `package.json` (doc Node.js)](https://nodejs.org/docs/latest-v24.x/api/packages.html#type)

## 01.2 - Écrire bonjour.js

<!-- goal: create, run -->

Cette section est un **objectif**. Les scripts suivants liront des fichiers et des arguments ; celui-ci montre d'abord ce que Node.js sait de la machine, grâce à l'objet global **`process`**, qui décrit le programme en cours.

🚧 **À écrire** : créez `bonjour.js` dans `~/byte-layers/node/first-steps`. Lancé avec `node bonjour.js`, il affiche quatre lignes :

1. `Bonjour depuis Node.js !`
2. `Version de Node :` suivi de la version de Node.js qui l'exécute ;
3. `Système :` suivi du nom du système (`darwin` pour macOS, `linux`, `win32`) ;
4. `Dossier courant :` suivi du dossier depuis lequel la commande a été lancée.

> 📖 [`process.version`](https://nodejs.org/docs/latest-v24.x/api/process.html#processversion) · [`process.platform`](https://nodejs.org/docs/latest-v24.x/api/process.html#processplatform) · [`process.cwd()`](https://nodejs.org/docs/latest-v24.x/api/process.html#processcwd)

```hint
`console.log` accepte plusieurs valeurs, séparées par des virgules, et les affiche séparées par une espace. Les trois informations viennent de `process` : deux sont des propriétés, la troisième est une fonction, qu'il faut appeler avec des parenthèses.
```

```verify
cd ~/byte-layers/node/first-steps 2>/dev/null || { echo "Le dossier ~/byte-layers/node/first-steps n'existe pas : lancez la section 01.1."; exit 1; }
[ -f bonjour.js ] || { echo "Il n'y a pas de bonjour.js dans ~/byte-layers/node/first-steps."; exit 1; }
OUT=$(node bonjour.js 2>&1) || { echo "node bonjour.js s'arrête sur une erreur :"; echo "$OUT" | head -5; exit 1; }
echo "$OUT" | grep -q "Bonjour depuis Node.js" || { echo "La première ligne doit dire « Bonjour depuis Node.js ! »."; exit 1; }
echo "$OUT" | grep -q "$(node -p process.version)" || { echo "La version de Node ($(node -p process.version)) n'apparaît pas : utilisez process.version."; exit 1; }
echo "$OUT" | grep -q "$(node -p process.platform)" || { echo "Le nom du système ($(node -p process.platform)) n'apparaît pas : utilisez process.platform."; exit 1; }
LOIN=$(cd / && node ~/byte-layers/node/first-steps/bonjour.js 2>&1)
echo "$LOIN" | grep -q "^Dossier courant : /$" || { echo "Lancé depuis /, bonjour.js doit afficher « Dossier courant : / » : le dossier du terminal, rendu par process.cwd(), et non celui du script. Il affiche : $(echo "$LOIN" | grep "Dossier courant")"; exit 1; }
echo "bonjour.js affiche le message, la version, le système et le dossier courant."
```

````solution
`bonjour.js` :

```javascript
console.log("Bonjour depuis Node.js !");
console.log("Version de Node :", process.version);
console.log("Système :", process.platform);
console.log("Dossier courant :", process.cwd());
```

Ou, depuis le terminal, la même chose écrite en une commande :

```bash
cat > ~/byte-layers/node/first-steps/bonjour.js <<'EOF'
console.log("Bonjour depuis Node.js !");
console.log("Version de Node :", process.version);
console.log("Système :", process.platform);
console.log("Dossier courant :", process.cwd());
EOF
```
````

> 🔍 **Comprendre la commande.** `cat > fichier <<'EOF'` écrit dans `fichier` toutes les lignes qui suivent, jusqu'à la ligne `EOF`. Les guillemets autour de `'EOF'` empêchent le terminal de remplacer les `$` du texte. Les solutions du lab sont toutes données sous les deux formes : le fichier à recopier dans l'éditeur, et cette commande qui l'écrit pour vous.

Lancez votre script :

```exec
cd ~/byte-layers/node/first-steps && node bonjour.js
```

Sous macOS, il affiche par exemple ces quatre lignes, une par `console.log` :

```text
Bonjour depuis Node.js !
Version de Node : v24.18.0
Système : darwin
Dossier courant : /Users/vous/byte-layers/node/first-steps
```

Le numéro de version exact dépend de votre installation, et le chemin commence par votre dossier personnel. Lancez maintenant le même script depuis votre dossier personnel, `cd ~ && node byte-layers/node/first-steps/bonjour.js` : la dernière ligne change. `process.cwd()` rend le dossier **du terminal**, pas celui du script ; c'est la clé de l'étape 03.
