---
title: "05 - Lancer les scripts par npm"
description: "Ajouter les scripts convertir et todos dans package.json, les lancer avec npm run, et passer un argument au script avec --"
---

Pour l'instant, il faut se souvenir du nom de chaque fichier et de ses arguments. Un projet Node.js range ses commandes dans **`package.json`**, sous la clé `"scripts"` : chacune a un nom court, et **`npm run <nom>`** la lance. Une personne qui reçoit le projet lit `package.json` et sait tout de suite comment s'en servir.

## 05.1 - Ajouter les scripts convertir et todos

<!-- goal: create, run -->

Cette section est un **objectif**. Un script npm est une ligne de commande, la même que celle que vous tapez dans le terminal. npm la lance depuis le dossier qui contient `package.json`.

🚧 **À écrire** : dans `package.json`, ajoutez deux scripts à côté du script `test` que `npm init` a créé :

- `convertir`, qui lance `node convertir.js` ;
- `todos`, qui lance `node todos.js`.

Vous pouvez éditer `package.json` à la main, ou le faire écrire par la commande `npm pkg set`.

> 📖 [La clé `scripts` (docs npm)](https://docs.npmjs.com/cli/v11/configuring-npm/package-json#scripts) · [`npm run` (docs npm)](https://docs.npmjs.com/cli/v11/commands/npm-run#description) · [`npm pkg set`](https://docs.npmjs.com/cli/v11/commands/npm-pkg#description)

```hint
La clé `"scripts"` est un objet : à chaque nom correspond une commande, et les entrées sont séparées par des virgules ; un JSON invalide casse toutes les commandes npm. `npm pkg set` accepte un chemin pointé, de la forme `scripts.<nom>="<commande>"`.
```

```verify
cd ~/byte-layers/node/first-steps 2>/dev/null || { echo "Le dossier ~/byte-layers/node/first-steps n'existe pas : lancez l'étape 01."; exit 1; }
node -e 'JSON.parse(require("node:fs").readFileSync("package.json", "utf8"))' 2>/dev/null || { echo "package.json n'est plus un JSON valide : vérifiez les virgules et les guillemets."; exit 1; }
npm pkg get scripts.convertir | grep -q "convertir.js" || { echo "Le script convertir doit lancer convertir.js avec node ; npm pkg get scripts.convertir donne : $(npm pkg get scripts.convertir)"; exit 1; }
npm pkg get scripts.todos | grep -q "todos.js" || { echo "Le script todos doit lancer todos.js avec node ; npm pkg get scripts.todos donne : $(npm pkg get scripts.todos)"; exit 1; }
OUT=$(npm run convertir 2>&1) || { echo "npm run convertir échoue :"; echo "$OUT" | tail -4; exit 1; }
echo "$OUT" | grep -q "5 emprunts écrits" || { echo "npm run convertir ne lance pas convertir.js : $OUT"; exit 1; }
OUT=$(npm run todos -- 2 2>&1) || { echo "npm run todos -- 2 échoue :"; echo "$OUT" | tail -4; exit 1; }
echo "$OUT" | grep -q "^Utilisateur 2 :" || { echo "npm run todos -- 2 doit lancer todos.js pour l'utilisateur 2 : $(echo "$OUT" | tail -3)"; exit 1; }
echo "Les scripts npm convertir et todos lancent vos deux scripts."
```

````solution
La clé `"scripts"` de `package.json` :

```json
"scripts": {
  "test": "echo \"Error: no test specified\" && exit 1",
  "convertir": "node convertir.js",
  "todos": "node todos.js"
},
```

Ou, depuis le terminal :

```bash
cd ~/byte-layers/node/first-steps && npm pkg set scripts.convertir="node convertir.js" scripts.todos="node todos.js"
```
````

Lancez le convertisseur par npm, depuis le dossier du projet :

```exec
cd ~/byte-layers/node/first-steps && npm run convertir
```

npm affiche d'abord la commande qu'il lance, précédée du nom et de la version du projet, puis la sortie du script :

```text
> first-steps@1.0.0 convertir
> node convertir.js

5 emprunts écrits dans data/emprunts.json
```

Les mots tapés après le nom du script lui sont passés. L'habitude est de les séparer par **`--`**, qui dit à npm « la suite est pour le script » :

```exec
cd ~/byte-layers/node/first-steps && npm run todos -- 3
```

npm lance `node todos.js 3`, et le script liste les 13 tâches à faire de l'utilisateur 3. Ici, `npm run todos 3` marcherait aussi ; le `--` devient indispensable dès qu'un argument commence par un tiret, comme `--verbose`, que npm prendrait sinon pour lui. La liste de tous les scripts du projet s'obtient avec `npm run`, sans nom.
