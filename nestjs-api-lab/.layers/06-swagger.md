---
title: "06 - Documenter l'API avec Swagger"
description: "Installer @nestjs/swagger, générer le document OpenAPI au démarrage et servir l'interface Swagger UI sur /api, puis activer le plugin de la CLI pour que les DTO et les types de retour soient décrits sans décorateur de plus."
---

Une API sert à d'autres : il leur faut sa **documentation**, la liste des routes, des corps attendus et des réponses. Le format standard est **OpenAPI** (anciennement Swagger), un document JSON ; l'interface **Swagger UI** l'affiche dans le navigateur, et permet d'essayer chaque route. Avec Express, il aurait fallu l'écrire à la main ou l'annoter dans des commentaires. Nest le **génère depuis le code** : les contrôleurs, les décorateurs et les DTO disent déjà presque tout.

## 06.1 - Le document OpenAPI et Swagger UI

<!-- goal: install, configure -->

Installez le module officiel :

```exec
cd ~/byte-layers/node/loans-nest && npm install @nestjs/swagger
```

Deux objets suffisent, importés de `@nestjs/swagger` :

| Objet | Rôle |
|---|---|
| `new DocumentBuilder()…build()` | les informations générales du document : `.setTitle('API des emprunts')`, `.setVersion('1.0')` |
| `SwaggerModule.setup(chemin, app, fabrique)` | sert Swagger UI sur ce chemin, et le document JSON sur le même chemin suivi de `-json` ; la fabrique est une fonction qui appelle `SwaggerModule.createDocument(app, config)` |

🚧 **À écrire** : dans `src/main.ts`, avant `app.listen`, construisez la configuration avec `DocumentBuilder` (titre « API des emprunts », version `1.0`), puis servez la documentation sur le chemin `api` avec `SwaggerModule.setup`.

📖 [Nest : OpenAPI, l'amorçage](https://docs.nestjs.com/openapi/introduction#bootstrap)

```hint
`const config = new DocumentBuilder().setTitle('API des emprunts').setVersion('1.0').build();`, puis `SwaggerModule.setup('api', app, () => SwaggerModule.createDocument(app, config));`.
```

Ouvrez [http://localhost:3051/api](http://localhost:3051/api) dans le navigateur : les six routes y sont, rangées par contrôleur. Dépliez `POST /loans` : le corps attendu est vide, `{}`. Swagger connaît les routes, mais pas encore la forme d'un emprunt.

```verify
cd ~/byte-layers/node/loans-nest 2>/dev/null || { echo "Le dossier ~/byte-layers/node/loans-nest n'existe pas : reprenez l'étape 01."; exit 1; }
T=$(mktemp -d)
npx nest build > "$T/build" 2>&1 || { echo "Le projet ne compile pas :"; grep -m 5 'error' "$T/build" || tail -n 5 "$T/build"; rm -rf "$T"; exit 1; }
PORT=3059 LOANS_FILE="$T/loans.json" node dist/main.js > "$T/log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null; rm -rf "$T"' EXIT
B=http://localhost:3059
for i in $(seq 1 50); do curl -s -o /dev/null "$B/" && break; sleep 0.2; done
curl -s -o /dev/null "$B/" || { echo "L'API ne démarre pas (le contrôle compile le projet et lance sa propre copie sur le port 3059) :"; tail -n 5 "$T/log"; exit 1; }
[ -d node_modules/@nestjs/swagger ] || { echo "@nestjs/swagger n'est pas installé : npm install @nestjs/swagger."; exit 1; }
curl -s "$B/api" | grep -qi 'swagger' || { echo "GET /api ne sert pas Swagger UI : SwaggerModule.setup('api', …) est-il appelé avant app.listen ?"; exit 1; }
curl -s "$B/api-json" > "$T/openapi.json"
node -e '
const d = JSON.parse(require("fs").readFileSync(process.argv[1], "utf8"));
const fail = (m) => { console.log(m); process.exit(1); };
if (d.info?.title !== "API des emprunts") fail(`Le titre du document est « ${d.info?.title} » : on attend « API des emprunts ».`);
for (const p of ["/loans", "/loans/{id}", "/health"]) if (!d.paths?.[p]) fail(`Le document OpenAPI ne décrit pas ${p}.`);
if (!d.paths["/loans/{id}"].put) fail("Le document ne décrit pas PUT /loans/{id}.");
' "$T/openapi.json" || exit 1
echo "La documentation est servie sur /api, et le document OpenAPI sur /api-json."
```

````solution
`src/main.ts` :

```typescript
import { ValidationPipe } from '@nestjs/common';
import { NestFactory } from '@nestjs/core';
import { DocumentBuilder, SwaggerModule } from '@nestjs/swagger';
import { AppModule } from './app.module.js';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.enableCors({ origin: 'http://localhost:3053' });
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, stopAtFirstError: true }));

  const config = new DocumentBuilder().setTitle('API des emprunts').setVersion('1.0').build();
  SwaggerModule.setup('api', app, () => SwaggerModule.createDocument(app, config));

  await app.listen(process.env.PORT ?? 3051);
}
await bootstrap();
```

Le fichier complet, écrit par une commande :

```bash
cd ~/byte-layers/node/loans-nest
mkdir -p src
cat > src/main.ts <<'EOF'
import { ValidationPipe } from '@nestjs/common';
import { NestFactory } from '@nestjs/core';
import { DocumentBuilder, SwaggerModule } from '@nestjs/swagger';
import { AppModule } from './app.module.js';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.enableCors({ origin: 'http://localhost:3053' });
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, stopAtFirstError: true }));

  const config = new DocumentBuilder().setTitle('API des emprunts').setVersion('1.0').build();
  SwaggerModule.setup('api', app, () => SwaggerModule.createDocument(app, config));

  await app.listen(process.env.PORT ?? 3051);
}
await bootstrap();
EOF
```
````

## 06.2 - Le plugin de la CLI : décrire les DTO sans effort

<!-- goal: configure -->

Pour décrire les propriétés d'un DTO, `@nestjs/swagger` propose le décorateur `@ApiProperty()`, à poser sur chacune. Le **plugin de la CLI** le fait à votre place : à la compilation, il lit les types TypeScript des DTO et des entités, et des décorateurs de class-validator, et ajoute les métadonnées. Il suffit de le déclarer dans la configuration de la CLI.

🚧 **À écrire** : dans `nest-cli.json`, déclarez le plugin de `@nestjs/swagger` dans les options de compilation, comme le décrit la page ci-dessous. Le mode surveillance ne relit pas ce fichier : **arrêtez** le serveur (Ctrl+C) et relancez `npm run start:dev`.

📖 [Nest : le plugin de la CLI pour OpenAPI](https://docs.nestjs.com/openapi/cli-plugin#using-the-cli-plugin)

```hint
Dans `compilerOptions`, à côté de `deleteOutDir` : `"plugins": ["@nestjs/swagger"]`.
```

Rechargez [http://localhost:3051/api](http://localhost:3051/api). Les schémas `CreateLoanDto` et `Loan` apparaissent en bas de page ; dans `POST /loans`, **Try it out** propose un exemple de corps. Remplissez-le, cliquez **Execute** : Swagger UI envoie la vraie requête, affiche la commande curl équivalente, le statut `201` et les en-têtes, dont `access-control-allow-origin`.

```gallery
- src: assets/swagger-list.png
  caption: "Swagger UI sur /api : les routes de AppController et de LoansController, et les schémas décrits par le plugin."
- src: assets/swagger-post.png
  caption: "POST /loans essayé depuis Swagger UI : le corps, la commande curl équivalente, la réponse 201 et ses en-têtes."
```

```verify
cd ~/byte-layers/node/loans-nest 2>/dev/null || { echo "Le dossier ~/byte-layers/node/loans-nest n'existe pas : reprenez l'étape 01."; exit 1; }
T=$(mktemp -d)
npx nest build > "$T/build" 2>&1 || { echo "Le projet ne compile pas :"; grep -m 5 'error' "$T/build" || tail -n 5 "$T/build"; rm -rf "$T"; exit 1; }
PORT=3059 LOANS_FILE="$T/loans.json" node dist/main.js > "$T/log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null; rm -rf "$T"' EXIT
B=http://localhost:3059
for i in $(seq 1 50); do curl -s -o /dev/null "$B/" && break; sleep 0.2; done
curl -s -o /dev/null "$B/" || { echo "L'API ne démarre pas (le contrôle compile le projet et lance sa propre copie sur le port 3059) :"; tail -n 5 "$T/log"; exit 1; }
grep -q '@nestjs/swagger' nest-cli.json || { echo "nest-cli.json ne déclare pas le plugin @nestjs/swagger dans compilerOptions.plugins."; exit 1; }
curl -s "$B/api-json" > "$T/openapi.json"
node -e '
const d = JSON.parse(require("fs").readFileSync(process.argv[1], "utf8"));
const s = d.components?.schemas?.CreateLoanDto;
if (!s) { console.log("Le document n a pas de schéma CreateLoanDto : le plugin est-il bien dans compilerOptions.plugins ?"); process.exit(1); }
for (const p of ["title", "borrower", "dueDate", "returned"]) if (!s.properties?.[p]) { console.log(`Le schéma CreateLoanDto ne décrit pas ${p}.`); process.exit(1); }
if (!(s.required ?? []).includes("title")) { console.log("Le schéma ne marque pas title comme obligatoire."); process.exit(1); }
' "$T/openapi.json" || exit 1
echo "Le plugin décrit CreateLoanDto, champ par champ, sans un seul @ApiProperty."
```

````solution
`nest-cli.json` :

```json
{
  "$schema": "https://json.schemastore.org/nest-cli",
  "collection": "@nestjs/schematics",
  "sourceRoot": "src",
  "compilerOptions": {
    "deleteOutDir": true,
    "plugins": ["@nestjs/swagger"]
  }
}
```

Le fichier complet, écrit par une commande :

```bash
cd ~/byte-layers/node/loans-nest
cat > nest-cli.json <<'EOF'
{
  "$schema": "https://json.schemastore.org/nest-cli",
  "collection": "@nestjs/schematics",
  "sourceRoot": "src",
  "compilerOptions": {
    "deleteOutDir": true,
    "plugins": ["@nestjs/swagger"]
  }
}
EOF
```
````
