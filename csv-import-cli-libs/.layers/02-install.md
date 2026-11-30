---
title: "02 - Créer le projet npm et installer les bibliothèques"
description: "Créer le package.json du lab avec npm init, installer commander et csv-parse avec npm install, puis lire ce que l'installation a écrit : dependencies, node_modules et package-lock.json."
---

La version à la main n'a besoin que de Node. La seconde a besoin de deux paquets npm, qu'il faut installer dans le dossier du lab et noter dans un `package.json`, pour que quelqu'un d'autre puisse les installer à son tour.

## 02.1 - Installer commander et csv-parse

<!-- goal: install -->

🚧 **À écrire** : dans le terminal, depuis `~/byte-layers/node/csv-import-libs`, créez le `package.json` du lab avec **`npm init -y`**, puis installez les deux bibliothèques avec **`npm install`**, suivi de leurs noms : `commander` et `csv-parse`.

📖 [`npm init` et l'option `-y`](https://docs.npmjs.com/cli/v11/commands/npm-init#yes) · [`npm install <nom>`](https://docs.npmjs.com/cli/v11/commands/npm-install) · [Le champ `dependencies` de package.json](https://docs.npmjs.com/cli/v11/configuring-npm/package-json#dependencies)

```hint
`-y` répond « oui » à toutes les questions de `npm init` : le `package.json` est écrit avec des valeurs par défaut. `npm install` accepte plusieurs noms à la suite : `npm install commander csv-parse`.
```

Le contrôle lit le `package.json` du lab et demande à Node de trouver les deux bibliothèques.

```verify
cd ~/byte-layers/node/csv-import-libs 2>/dev/null || { echo "Le dossier ~/byte-layers/node/csv-import-libs n'existe pas : jouez l'étape 01."; exit 1; }
[ -f package.json ] || { echo "Il n'y a pas de package.json dans ~/byte-layers/node/csv-import-libs : lancez npm init -y depuis ce dossier."; exit 1; }
node -e '
const deps = JSON.parse(require("fs").readFileSync("package.json", "utf8")).dependencies ?? {};
for (const name of ["commander", "csv-parse"]) if (!deps[name]) { console.log(`${name} n est pas dans les dependencies de package.json : npm install ${name}.`); process.exit(1); }
' || exit 1
[ -d node_modules/commander ] && [ -d node_modules/csv-parse ] || { echo "Les deux paquets sont notés dans package.json mais absents de node_modules : relancez npm install."; exit 1; }
echo "commander et csv-parse sont installés et notés dans package.json."
```

````solution
Depuis le dossier du lab, deux commandes :

```bash
cd ~/byte-layers/node/csv-import-libs && npm init -y && npm install commander csv-parse
```
````

Une fois l'installation faite, regardez ce que npm a ajouté au `package.json`.

```exec
cd ~/byte-layers/node/csv-import-libs && grep -A3 '"dependencies"' package.json
```

Le terminal montre le champ `dependencies`, avec une version par bibliothèque :

```text
  "dependencies": {
    "commander": "^15.1.0",
    "csv-parse": "^7.0.3"
  }
```

Le `^` devant chaque version laisse npm installer une version plus récente tant que le premier nombre ne change pas. Les versions exactes installées sont notées dans **`package-lock.json`**, et le code des paquets est dans **`node_modules/`** : ce dossier se recrée avec `npm install`, on ne le copie ni ne le partage. `npm init -y` écrit aussi `"type": "commonjs"` dans `package.json` ; cela ne gêne pas ce lab, parce qu'un fichier `.mjs` est toujours lu comme un module ES, avec `import`.
