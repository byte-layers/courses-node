---
title: "07 - Écrire trois tests avec node:test, moins guidé"
description: "Écrire soi-même trois tests d'API avec le lanceur intégré à Node (node:test) et fetch : l'application démarrée sur un port libre, un fichier de données temporaire, une création, un refus et un 404. Moins guidé : le nécessaire est donné, l'assemblage est à vous."
---

Jusqu'ici, vous avez testé à la main, avec curl. Un test automatique refait ces vérifications à chaque changement, en une commande. Pour une fois, pas de nouvelle dépendance : Node fournit son propre lanceur de tests, **`node:test`**, et `fetch` pour appeler l'API. Cette étape est **moins guidée** : la consigne dit ce que les tests doivent prouver et donne les outils ; l'assemblage est à vous.

## 07.1 - Trois tests de l'API

<!-- goal: test -->

Les tests ne doivent pas toucher à `data/loans.json`, ni dépendre du serveur lancé dans l'autre terminal. Deux décisions des étapes précédentes le permettent :

| Décision | Ce qu'elle permet dans un test |
|---|---|
| `app.js` exporte l'application sans la démarrer (étape 01) | `app.listen(0)` la démarre sur un **port libre** choisi par le système ; `server.address().port` le donne |
| le repository lit `process.env.LOANS_FILE` (étape 02) | pointer `LOANS_FILE` vers un fichier d'un dossier temporaire, avant le premier appel |

🚧 **À écrire** : créez `test/loans.test.js`, avec trois tests :

1. `POST /loans` avec un emprunt valide, sans `returned`, répond `201`, et l'emprunt rendu a `returned` à `false` ;
2. `POST /loans` sans titre répond `400` ;
3. `GET /loans/999` répond `404`.

Avant les tests (`before`), créez un dossier temporaire, réglez `LOANS_FILE`, importez l'application et démarrez-la sur un port libre ; après les tests (`after`), arrêtez le serveur. Enfin, réglez le script `test` du `package.json` sur `node --test` : sans argument, il trouve seul les fichiers `*.test.js`.

Les outils, tous fournis par Node :

| Outil | Pour |
|---|---|
| `test`, `before`, `after` de `node:test` | déclarer un test, et ce qui se fait avant et après |
| `assert.equal(réel, attendu)` de `node:assert/strict` | comparer, et faire échouer le test sinon |
| `mkdtemp(join(tmpdir(), 'loans-'))` de `node:fs/promises`, `node:os`, `node:path` | créer un dossier temporaire unique |
| `once(server, 'listening')` de `node:events` | attendre que le serveur écoute |
| `fetch(url, { method, headers, body })` | envoyer la requête, puis `res.status` et `await res.json()` |

📖 [`node:test` : `test`, `before`, `after`](https://nodejs.org/api/test.html#beforefn-options) · [Lancer les tests : `node --test`](https://nodejs.org/api/test.html#running-tests-from-the-command-line) · [`assert.equal` en mode strict](https://nodejs.org/api/assert.html#strict-assertion-mode) · [`events.once`](https://nodejs.org/api/events.html#eventsonceemitter-name-options) · [`fsPromises.mkdtemp`](https://nodejs.org/api/fs.html#fspromisesmkdtempprefix-options)

```hint
Dans `before`, l'ordre compte : `process.env.LOANS_FILE = …` d'abord, puis `const { app } = await import('../src/app.js');`, puis `server = app.listen(0); await once(server, 'listening');`. L'adresse de base : `` `http://localhost:${server.address().port}` ``. Le corps d'un `POST` : `body: JSON.stringify({ … })`, et l'en-tête `'Content-Type': 'application/json'`.
```

Lancez les tests ; `npm test` est un raccourci de `npm run test` :

```bash
cd ~/byte-layers/node/loans-express && npm test
```

Les lignes de morgan se mêlent au rapport, puisque l'application tourne pour de vrai. La fin du rapport compte les tests : `ℹ tests 3`, `ℹ pass 3`, `ℹ fail 0`.

🧪 **Expérience — un test qui échoue.** Dans `src/loan-schema.js`, retirez `.min(1, …)` du titre, et relancez `npm test` : le test « sans titre » passe toujours (le titre manque, `z.string` le refuse), mais un titre vide `""` serait accepté. Ajoutez un quatrième test qui envoie `title: ''` : il échoue, `✖`, avec l'attendu et le reçu. Remettez `.min(1, …)` : il passe. Un test ne protège que ce qu'il vérifie.

Le contrôle lance `npm test`, puis le relance sur une **copie** de l'API dont les routes n'ont plus `validate(loanSchema)` : vos tests doivent y échouer. Un test qui passe quoi que fasse l'API ne protège rien.

```verify
cd ~/byte-layers/node/loans-express 2>/dev/null || { echo "Le dossier ~/byte-layers/node/loans-express n'existe pas."; exit 1; }
ls test/*.test.js >/dev/null 2>&1 || { echo "Il n'y a pas de fichier test/*.test.js."; exit 1; }
grep -q '"test": "node --test' package.json || { echo "Le script test du package.json ne lance pas node --test : npm pkg set scripts.test=\"node --test\"."; exit 1; }
B=$(shasum data/loans.json 2>/dev/null)
OUT=$(npm test 2>&1); RC=$?
[ $RC -eq 0 ] || { echo "npm test échoue :"; echo "$OUT" | grep -E '✖|fail|Error|expected|actual' | head -n 15; exit 1; }
P=$(echo "$OUT" | sed -n 's/^ℹ pass \([0-9]*\).*/\1/p' | tail -1)
[ "${P:-0}" -ge 3 ] || { echo "npm test passe avec ${P:-0} test(s) : on en attend au moins 3."; exit 1; }
[ "$B" = "$(shasum data/loans.json 2>/dev/null)" ] || { echo "Les tests ont modifié data/loans.json : réglez process.env.LOANS_FILE avant d'importer l'application."; exit 1; }
M=$(mktemp -d)
trap 'rm -rf "$M"' EXIT
cp -R src test package.json "$M"/ && ln -s "$PWD/node_modules" "$M/node_modules"
perl -0pi -e 's/validate\(\s*\w+\s*\)\s*,\s*//g' "$M/src/loans-router.js"
(cd "$M" && npm test >/dev/null 2>&1) && { echo "Vos tests passent encore sur une copie de l'API dont les routes n'ont plus validate(loanSchema) : ils ne vérifient pas qu'un emprunt invalide est refusé."; exit 1; }
echo "$P tests passent, sans toucher à data/loans.json, et ils échouent sur une copie de l'API sans validation."
```

````solution
`test/loans.test.js` :

```javascript
import { after, before, test } from 'node:test';
import assert from 'node:assert/strict';
import { once } from 'node:events';
import { mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

let server;
let base;

before(async () => {
  const dir = await mkdtemp(join(tmpdir(), 'loans-'));
  process.env.LOANS_FILE = join(dir, 'loans.json');
  const { app } = await import('../src/app.js');
  server = app.listen(0);
  await once(server, 'listening');
  base = `http://localhost:${server.address().port}`;
});

after(() => server.close());

test('POST /loans crée un emprunt et répond 201', async () => {
  const res = await fetch(`${base}/loans`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title: 'Dune', borrower: 'Karim', dueDate: '2026-12-15' }),
  });
  assert.equal(res.status, 201);
  const loan = await res.json();
  assert.equal(loan.title, 'Dune');
  assert.equal(loan.returned, false);
});

test('POST /loans refuse un emprunt sans titre', async () => {
  const res = await fetch(`${base}/loans`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ borrower: 'Karim', dueDate: '2026-12-15' }),
  });
  assert.equal(res.status, 400);
});

test('GET /loans/999 répond 404', async () => {
  const res = await fetch(`${base}/loans/999`);
  assert.equal(res.status, 404);
});
```

Et le script, dans le terminal : `npm pkg set scripts.test="node --test"`.

Les fichiers complets, écrits par une commande :

```bash
cd ~/byte-layers/node/loans-express
mkdir -p test
cat > test/loans.test.js <<'EOF'
import { after, before, test } from 'node:test';
import assert from 'node:assert/strict';
import { once } from 'node:events';
import { mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

let server;
let base;

before(async () => {
  const dir = await mkdtemp(join(tmpdir(), 'loans-'));
  process.env.LOANS_FILE = join(dir, 'loans.json');
  const { app } = await import('../src/app.js');
  server = app.listen(0);
  await once(server, 'listening');
  base = `http://localhost:${server.address().port}`;
});

after(() => server.close());

test('POST /loans crée un emprunt et répond 201', async () => {
  const res = await fetch(`${base}/loans`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title: 'Dune', borrower: 'Karim', dueDate: '2026-12-15' }),
  });
  assert.equal(res.status, 201);
  const loan = await res.json();
  assert.equal(loan.title, 'Dune');
  assert.equal(loan.returned, false);
});

test('POST /loans refuse un emprunt sans titre', async () => {
  const res = await fetch(`${base}/loans`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ borrower: 'Karim', dueDate: '2026-12-15' }),
  });
  assert.equal(res.status, 400);
});

test('GET /loans/999 répond 404', async () => {
  const res = await fetch(`${base}/loans/999`);
  assert.equal(res.status, 404);
});
EOF
npm pkg set scripts.test="node --test"
```
````
