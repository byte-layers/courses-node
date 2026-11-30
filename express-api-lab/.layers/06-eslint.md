---
title: "06 - Ajouter le lint avec ESLint"
description: "Installer ESLint en dépendance de développement, écrire sa configuration à plat (eslint.config.js) avec les règles recommandées et les variables globales de Node, lancer npm run lint, et régler la règle no-unused-vars pour le paramètre inutilisé du gestionnaire d'erreurs."
---

Node exécute un code qui contient une variable jamais utilisée, une faute de frappe dans un nom, ou une comparaison toujours fausse : rien ne vous prévient avant que la route concernée soit appelée. Un **linter** lit le code sans l'exécuter et signale ces erreurs. Express n'en impose aucun ; vous ajoutez le plus répandu, **ESLint**. C'est un outil de développement : il s'installe en **`devDependencies`**, ce qui veut dire qu'un serveur de production, qui installe avec `npm install --omit=dev`, ne le télécharge pas.

## 06.1 - Installer et configurer ESLint

<!-- goal: install, configure -->

Installez ESLint et ses deux compagnons, en dépendances de développement (`-D`) :

```exec
cd ~/byte-layers/node/loans-express && npm install -D eslint @eslint/js globals
```

| Paquet | Rôle |
|---|---|
| `eslint` | le linter et sa commande |
| `@eslint/js` | les règles **recommandées** pour JavaScript, une liste choisie par l'équipe d'ESLint |
| `globals` | les listes des variables globales de chaque environnement : `process` et `console` existent dans Node, `document` dans le navigateur |

ESLint se configure dans **`eslint.config.js`**, à la racine du projet : un module qui exporte un tableau d'objets de configuration, appliqués dans l'ordre.

🚧 **À écrire** : créez `eslint.config.js` avec le squelette suivant, et complétez le `TODO`. Ajoutez ensuite au `package.json` un script `lint` qui lance `eslint .`, avec `npm pkg set`.

```javascript
import js from '@eslint/js';
import globals from 'globals';

export default [
  js.configs.recommended,
  {
    // TODO : languageOptions, dont la clé globals vaut les globales de Node
  },
];
```

📖 [ESLint : la configuration à plat, `eslint.config.js`](https://eslint.org/docs/latest/use/configure/configuration-files#configuration-file) · [ESLint : déclarer les variables globales](https://eslint.org/docs/latest/use/configure/language-options#predefined-global-variables)

```hint
`languageOptions: { globals: globals.node }`. Le script : `npm pkg set scripts.lint="eslint ."`. Sans `globals.node`, ESLint signale `'process' is not defined` dans `server.js`.
```

Lancez le lint sur tout le projet ; `node_modules` est ignoré d'office :

```bash
cd ~/byte-layers/node/loans-express && npm run lint
```

ESLint trouve une erreur, et la commande échoue (code de sortie 1) :

```text
src/app.js
  22:25  error  '_next' is defined but never used  no-unused-vars

✖ 1 problem (1 error, 0 warnings)
```

```verify
D=~/byte-layers/node/loans-express
[ -d "$D/node_modules/eslint" ] || { echo "ESLint n'est pas installé : npm install -D eslint @eslint/js globals."; exit 1; }
grep -A5 '"devDependencies"' "$D/package.json" | grep -q '"eslint"' || { echo "eslint n'est pas dans devDependencies : installez-le avec -D."; exit 1; }
[ -f "$D/eslint.config.js" ] || { echo "Il n'y a pas de eslint.config.js à la racine de $D."; exit 1; }
grep -q '"lint": "eslint' "$D/package.json" || { echo "Le package.json n'a pas de script lint qui lance eslint."; exit 1; }
cd "$D" && OUT=$(npx eslint src/server.js 2>&1) || { echo "ESLint signale des erreurs dans server.js : les globales de Node sont-elles déclarées (globals.node) ?"; echo "$OUT"; exit 1; }
echo "ESLint est installé, configuré, et lance ses règles recommandées."
```

````solution
`eslint.config.js` :

```javascript
import js from '@eslint/js';
import globals from 'globals';

export default [
  js.configs.recommended,
  {
    languageOptions: { globals: globals.node },
  },
];
```

Et le script, dans le terminal : `npm pkg set scripts.lint="eslint ."`.

Les fichiers complets, écrits par une commande :

```bash
cd ~/byte-layers/node/loans-express
cat > eslint.config.js <<'EOF'
import js from '@eslint/js';
import globals from 'globals';

export default [
  js.configs.recommended,
  {
    languageOptions: { globals: globals.node },
  },
];
EOF
npm pkg set scripts.lint="eslint ."
```
````

## 06.2 - Régler une règle plutôt que la subir

<!-- goal: configure -->

L'erreur est juste en général, et fausse ici. La règle `no-unused-vars` signale un paramètre jamais lu ; mais le gestionnaire d'erreurs **doit** avoir quatre paramètres, sinon Express le prend pour un middleware ordinaire et ne lui passe jamais les erreurs. Supprimer `_next` casserait l'API ; désactiver la règle ferait perdre ses vrais signalements. On la **règle** : l'option `argsIgnorePattern` dit d'ignorer les paramètres dont le nom correspond à une expression régulière, et la convention est un nom qui commence par `_`.

🚧 **À écrire** : dans le second objet de `eslint.config.js`, ajoutez une clé `rules` qui règle `no-unused-vars` au niveau `'error'`, avec l'option `argsIgnorePattern: '^_'`. Relancez `npm run lint` : plus aucune erreur, et la commande rend 0.

📖 [ESLint : `no-unused-vars` et `argsIgnorePattern`](https://eslint.org/docs/latest/rules/no-unused-vars#argsignorepattern) · [ESLint : régler une règle](https://eslint.org/docs/latest/use/configure/rules#use-configuration-files)

```hint
Une règle se règle par un tableau : le niveau d'abord, puis ses options, `'no-unused-vars': ['error', { argsIgnorePattern: '^_' }]`.
```

🧪 **Expérience — une vraie erreur.** Dans `src/loans-router.js`, écrivez `loan.titel` au lieu de `loan.title` dans une route, puis ajoutez une ligne `const unused = 1;`. `npm run lint` signale la seconde (`'unused' is assigned a value but never used`), pas la première : ESLint ne connaît pas la forme de vos objets, c'est le rôle d'un vérificateur de types comme TypeScript. Annulez les deux changements.

```verify
cd ~/byte-layers/node/loans-express 2>/dev/null || { echo "Le dossier ~/byte-layers/node/loans-express n'existe pas."; exit 1; }
grep -q '_next' src/app.js || { echo "Le gestionnaire d'erreurs n'a plus de quatrième paramètre _next : Express ne lui passerait plus les erreurs. Remettez (err, req, res, _next)."; exit 1; }
OUT=$(npm run lint 2>&1) || { echo "npm run lint échoue encore :"; echo "$OUT" | tail -n 15; exit 1; }
grep -q 'argsIgnorePattern' eslint.config.js || { echo "Le lint passe, mais eslint.config.js ne règle pas argsIgnorePattern : la règle a-t-elle été désactivée ?"; exit 1; }
grep -Eq "no-unused-vars['\"]?: *['\"]?(off|0)" eslint.config.js && { echo "no-unused-vars est désactivée : réglez-la plutôt avec argsIgnorePattern."; exit 1; }
echo "npm run lint passe, et no-unused-vars reste active."
```

````solution
`eslint.config.js` :

```javascript
import js from '@eslint/js';
import globals from 'globals';

export default [
  js.configs.recommended,
  {
    languageOptions: { globals: globals.node },
    rules: {
      'no-unused-vars': ['error', { argsIgnorePattern: '^_' }],
    },
  },
];
```

Et le script, dans le terminal : `npm pkg set scripts.lint="eslint ."`.

Les fichiers complets, écrits par une commande :

```bash
cd ~/byte-layers/node/loans-express
cat > eslint.config.js <<'EOF'
import js from '@eslint/js';
import globals from 'globals';

export default [
  js.configs.recommended,
  {
    languageOptions: { globals: globals.node },
    rules: {
      'no-unused-vars': ['error', { argsIgnorePattern: '^_' }],
    },
  },
];
EOF
npm pkg set scripts.lint="eslint ."
```
````
