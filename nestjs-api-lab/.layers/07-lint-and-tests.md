---
title: "07 - Lint et tests e2e, moins guidé"
description: "Lancer le linter oxlint fourni par le projet et corriger ses avertissements, puis écrire trois tests e2e avec Vitest, supertest et le module de test de Nest, sur un fichier de données temporaire. Moins guidé : les outils sont déjà installés, l'assemblage est à vous."
---

Avec Express, le lint et les tests demandent d'installer et de configurer ESLint, puis de démarrer l'application sur un port libre. Ici, la CLI a tout installé dès l'étape 01 : **oxlint** pour le lint, **Vitest** pour les tests, **supertest** pour envoyer des requêtes à l'application sans la mettre en écoute, et `@nestjs/testing` pour la construire dans un test. Cette étape est **moins guidée** : à vous d'assembler.

## 07.1 - Un lint sans avertissement

Lancez le lint :

```bash
cd ~/byte-layers/node/loans-nest && npm run lint
```

Si oxlint signale des avertissements (`warning`), corrigez-les dans le code : chaque ligne donne le fichier, la ligne, la règle et une aide. Un paramètre inutilisé, par exemple, se retire, ou se renomme avec un `_` en tête. Un lint propre n'affiche rien après le rappel de sa commande, `oxlint --type-aware src/ test/`. Si vous avez suivi les solutions, il n'y a rien à corriger ; un code écrit autrement peut en avoir.

📖 [oxlint : la ligne de commande](https://oxc.rs/docs/guide/usage/linter/cli.html)

```acknowledge
npm run lint ne signale rien, ou j'ai corrigé ce qu'il signalait
```

## 07.2 - Trois tests e2e

<!-- goal: test -->

Un test **e2e** (de bout en bout) passe par toute l'application : requête HTTP, pipes, contrôleur, service, fichier. Le projet en contient déjà un, `test/app.e2e-spec.ts`, écrit pour l'exemple `Hello World!` : lancé tel quel, il échoue.

🚧 **À écrire** : remplacez `test/app.e2e-spec.ts` par `test/loans.e2e-spec.ts`, avec trois tests :

1. `POST /loans` avec un emprunt valide, sans `returned`, répond `201`, et l'emprunt rendu a `returned` à `false` ;
2. `POST /loans` sans titre répond `400` ;
3. `GET /loans/999` répond `404`.

Avant les tests, pointez `process.env.LOANS_FILE` vers un fichier d'un dossier temporaire, construisez l'application à partir d'`AppModule` avec le module de test, **appliquez le même `ValidationPipe` que dans `main.ts`** (le test ne passe pas par `main.ts`), puis initialisez-la. Après les tests, fermez-la. Lancez les tests avec `npm run test:e2e`.

| Outil | Pour |
|---|---|
| `Test.createTestingModule({ imports: [AppModule] }).compile()` de `@nestjs/testing` | construire les modules de l'application, comme au démarrage |
| `moduleRef.createNestApplication()`, `app.init()`, `app.close()` | créer l'application, l'initialiser sans la mettre en écoute, la fermer |
| `request(app.getHttpServer()).post('/loans').send({ … }).expect(201)` de `supertest` | envoyer une requête et vérifier le statut |
| `describe`, `beforeAll`, `afterAll`, `it`, `expect` | les fonctions de Vitest, disponibles sans import dans ce projet |

📖 [Nest : les tests de bout en bout](https://docs.nestjs.com/fundamentals/testing#end-to-end-testing) · [supertest : vérifier une réponse](https://github.com/forwardemail/supertest#example)

```hint
Le service lit `process.env.LOANS_FILE` à sa création : réglez-le en premier dans `beforeAll`, avant `Test.createTestingModule(…)`. Pour vérifier un champ du corps : `.expect((res) => expect(res.body.returned).toBe(false))`. Le fichier `test/app.e2e-spec.ts` de départ montre la forme d'un test complet.
```

Lancez les tests ; Vitest compile le TypeScript lui-même :

```bash
cd ~/byte-layers/node/loans-nest && npm run test:e2e
```

Le rapport finit par `Test Files  1 passed (1)` et `Tests  3 passed (3)`. Les lignes `[HTTP]` de votre middleware s'y mêlent : le test passe par toute l'application.

🧪 **Expérience — oublier le pipe.** Commentez la ligne `app.useGlobalPipes(…)` du test, et relancez : le test « sans titre » échoue, `expected 400 "Bad Request", got 201 "Created"`. Ce que `main.ts` configure n'existe pas dans un test qui ne passe pas par lui. Remettez la ligne.

Le contrôle lance `npm run test:e2e`, puis le relance sur une **copie** du projet sans `useGlobalPipes` : vos tests doivent y échouer. Un test qui passe quoi que fasse l'API ne protège rien.

```verify
cd ~/byte-layers/node/loans-nest 2>/dev/null || { echo "Le dossier ~/byte-layers/node/loans-nest n'existe pas."; exit 1; }
ls test/*.e2e-spec.ts >/dev/null 2>&1 || { echo "Il n'y a pas de fichier test/*.e2e-spec.ts."; exit 1; }
B=$(shasum data/loans.json 2>/dev/null)
OUT=$(npm run test:e2e 2>&1); RC=$?
[ $RC -eq 0 ] || { echo "npm run test:e2e échoue :"; echo "$OUT" | grep -E 'FAIL|×|✗|Error|expected' | head -n 15; exit 1; }
P=$(echo "$OUT" | sed -n 's/.*Tests  *\([0-9]*\) passed.*/\1/p' | tail -1)
[ "${P:-0}" -ge 3 ] || { echo "npm run test:e2e passe avec ${P:-0} test(s) : on en attend au moins 3."; exit 1; }
[ "$B" = "$(shasum data/loans.json 2>/dev/null)" ] || { echo "Les tests ont modifié data/loans.json : réglez process.env.LOANS_FILE avant de construire l'application."; exit 1; }
M=$(mktemp -d)
trap 'rm -rf "$M"' EXIT
cp -R src test package.json nest-cli.json tsconfig.json tsconfig.build.json vitest.config.ts vitest.config.e2e.ts "$M"/ 2>/dev/null; ln -s "$PWD/node_modules" "$M/node_modules"
find "$M/src" "$M/test" -name '*.ts' -exec perl -ni -e 'print unless /useGlobalPipes/' {} +
(cd "$M" && npm run test:e2e >/dev/null 2>&1) && { echo "Vos tests passent encore sur une copie du projet sans ValidationPipe (useGlobalPipes retiré) : ils ne vérifient pas qu'un emprunt invalide est refusé."; exit 1; }
echo "$P tests e2e passent, sans toucher à data/loans.json, et ils échouent sur une copie du projet sans validation."
```

````solution
`test/loans.e2e-spec.ts` :

```typescript
import { mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { INestApplication, ValidationPipe } from '@nestjs/common';
import { Test } from '@nestjs/testing';
import request from 'supertest';
import { AppModule } from '../src/app.module.js';

describe('/loans (e2e)', () => {
  let app: INestApplication;

  beforeAll(async () => {
    process.env.LOANS_FILE = join(await mkdtemp(join(tmpdir(), 'loans-')), 'loans.json');
    const moduleRef = await Test.createTestingModule({ imports: [AppModule] }).compile();
    app = moduleRef.createNestApplication();
    app.useGlobalPipes(new ValidationPipe({ whitelist: true, stopAtFirstError: true }));
    await app.init();
  });

  afterAll(async () => {
    await app.close();
  });

  it('POST /loans crée un emprunt et répond 201', () => {
    return request(app.getHttpServer())
      .post('/loans')
      .send({ title: 'Dune', borrower: 'Karim', dueDate: '2026-12-15' })
      .expect(201)
      .expect((res) => expect(res.body.returned).toBe(false));
  });

  it('POST /loans refuse un emprunt sans titre', () => {
    return request(app.getHttpServer())
      .post('/loans')
      .send({ borrower: 'Karim', dueDate: '2026-12-15' })
      .expect(400);
  });

  it('GET /loans/999 répond 404', () => {
    return request(app.getHttpServer()).get('/loans/999').expect(404);
  });
});
```

Puis, dans le terminal : `rm test/app.e2e-spec.ts`.

Les fichiers complets, écrits par une commande :

```bash
cd ~/byte-layers/node/loans-nest
mkdir -p test
cat > test/loans.e2e-spec.ts <<'EOF'
import { mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { INestApplication, ValidationPipe } from '@nestjs/common';
import { Test } from '@nestjs/testing';
import request from 'supertest';
import { AppModule } from '../src/app.module.js';

describe('/loans (e2e)', () => {
  let app: INestApplication;

  beforeAll(async () => {
    process.env.LOANS_FILE = join(await mkdtemp(join(tmpdir(), 'loans-')), 'loans.json');
    const moduleRef = await Test.createTestingModule({ imports: [AppModule] }).compile();
    app = moduleRef.createNestApplication();
    app.useGlobalPipes(new ValidationPipe({ whitelist: true, stopAtFirstError: true }));
    await app.init();
  });

  afterAll(async () => {
    await app.close();
  });

  it('POST /loans crée un emprunt et répond 201', () => {
    return request(app.getHttpServer())
      .post('/loans')
      .send({ title: 'Dune', borrower: 'Karim', dueDate: '2026-12-15' })
      .expect(201)
      .expect((res) => expect(res.body.returned).toBe(false));
  });

  it('POST /loans refuse un emprunt sans titre', () => {
    return request(app.getHttpServer())
      .post('/loans')
      .send({ borrower: 'Karim', dueDate: '2026-12-15' })
      .expect(400);
  });

  it('GET /loans/999 répond 404', () => {
    return request(app.getHttpServer()).get('/loans/999').expect(404);
  });
});
EOF
rm -f test/app.e2e-spec.ts
```
````
