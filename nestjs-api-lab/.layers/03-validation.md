---
title: "03 - Valider les corps avec un DTO et ValidationPipe"
description: "Installer class-validator et class-transformer, décrire un emprunt valide par les décorateurs d'une classe DTO, avec des messages en français, puis activer ValidationPipe pour toute l'application : un corps invalide reçoit 400 et la liste des erreurs."
---

Avec Express, la validation demande une bibliothèque (zod, par exemple) et un middleware écrit à la main. Nest fournit le middleware, sous le nom de **pipe** : `ValidationPipe` contrôle chaque corps de requête avant qu'il n'atteigne le contrôleur. Il lui faut une description de ce qui est valide : la classe **DTO**, que la CLI a créée vide, et des **décorateurs** posés sur ses propriétés.

## 03.1 - Le DTO d'un emprunt, et ValidationPipe

<!-- goal: implement, configure -->

`ValidationPipe` s'appuie sur deux paquets qu'il faut installer : **class-validator** fournit les décorateurs de règles (`@IsString()`, `@IsNotEmpty()`…), et **class-transformer** change le JSON reçu en instance de la classe DTO, pour que ces règles s'appliquent.

```exec
cd ~/byte-layers/node/loans-nest && npm install class-validator class-transformer
```

Chaque décorateur prend en dernier argument des options, dont `message` : le texte renvoyé quand la règle échoue. Sans lui, le message est en anglais (`title must be a string`).

| Propriété | Règles | Décorateurs |
|---|---|---|
| `title` | une chaîne non vide | `@IsString()`, `@IsNotEmpty()` |
| `borrower` | une chaîne non vide | les mêmes |
| `dueDate` | une date ISO 8601, par exemple `2026-12-15` | `@IsISO8601({ strict: true })` |
| `returned` | facultatif ; un booléen, `false` par défaut | `@IsOptional()`, `@IsBoolean()`, et `= false` |

🚧 **À écrire** : complétez la classe de `src/loans/dto/create-loan.dto.ts` avec les quatre propriétés et leurs décorateurs, importés de `class-validator`. Les messages : « le titre est obligatoire », « l'emprunteur est obligatoire », « la date doit être au format AAAA-MM-JJ », « returned doit valoir true ou false ».

Puis, dans `src/main.ts`, activez le pipe pour toute l'application, juste après la création de `app` : `app.useGlobalPipes(new ValidationPipe({ … }))`, avec `ValidationPipe` importé de `@nestjs/common`, et deux options :

| Option | Effet |
|---|---|
| `whitelist: true` | retire du corps les propriétés sans décorateur : un `"admin": true` n'arrive jamais au service |
| `stopAtFirstError: true` | une seule erreur par propriété : un titre absent n'est signalé qu'une fois, et pas par `@IsString` puis `@IsNotEmpty` |

📖 [Nest : la validation avec `ValidationPipe`](https://docs.nestjs.com/application/validation#using-the-built-in-validationpipe) · [Nest : `whitelist`, retirer les propriétés inconnues](https://docs.nestjs.com/application/validation#stripping-properties) · [class-validator : les décorateurs](https://github.com/typestack/class-validator#validation-decorators)

```hint
Une propriété et ses décorateurs : `@IsString({ message: 'le titre est obligatoire' })`, `@IsNotEmpty({ message: 'le titre est obligatoire' })`, puis `title: string;`. Pour `@IsISO8601`, les options de la règle viennent d'abord, celles du message ensuite : `@IsISO8601({ strict: true }, { message: '…' })`.
```

Envoyez un emprunt faux sur tous les champs :

```bash
curl -X POST http://localhost:3051/loans -H "Content-Type: application/json" -d '{"title":"","dueDate":"15/12/2026","returned":"oui"}'
```

La réponse est un `400`, au format d'erreur de Nest, avec un message par champ :

```text
{"message":["le titre est obligatoire","l'emprunteur est obligatoire","la date doit être au format AAAA-MM-JJ","returned doit valoir true ou false"],"error":"Bad Request","statusCode":400}
```

Un emprunt valide passe, et atteint le service, qui répond encore une phrase : `This action adds a new loan`. Un JSON mal formé reçoit aussi un `400` en JSON, sans rien écrire : Nest a son propre gestionnaire d'erreurs.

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
[ -d node_modules/class-validator ] && [ -d node_modules/class-transformer ] || { echo "class-validator ou class-transformer n'est pas installé : npm install class-validator class-transformer."; exit 1; }
C=$(curl -s -o "$T/bad.json" -w '%{http_code}' -X POST "$B/loans" -H "Content-Type: application/json" -d '{"title":"","dueDate":"demain"}')
[ "$C" = "400" ] || { echo "Un emprunt sans titre ni emprunteur répond $C : on attend 400. app.useGlobalPipes(new ValidationPipe(…)) est-il dans main.ts ?"; exit 1; }
node -e '
const b = JSON.parse(require("fs").readFileSync(process.argv[1], "utf8"));
const m = Array.isArray(b.message) ? b.message : [];
const want = ["le titre est obligatoire", "l" + String.fromCharCode(39) + "emprunteur est obligatoire", "la date doit être au format AAAA-MM-JJ"];
for (const w of want) if (!m.includes(w)) { console.log(`La réponse 400 ne contient pas le message « ${w} » : ${JSON.stringify(b)}`); process.exit(1); }
if (m.length !== new Set(m).size) { console.log(`Un message apparaît deux fois : ajoutez stopAtFirstError: true. ${JSON.stringify(m)}`); process.exit(1); }
' "$T/bad.json" || exit 1
C=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$B/loans" -H "Content-Type: application/json" -d '{"title":"Contrôle","borrower":"verify","dueDate":"2026-12-31"}')
[ "$C" = "201" ] || { echo "Un emprunt valide répond $C : on attend 201."; exit 1; }
echo "Le DTO refuse les emprunts invalides en 400, un message par champ."
```

````solution
`src/loans/dto/create-loan.dto.ts` :

```typescript
import { IsBoolean, IsISO8601, IsNotEmpty, IsOptional, IsString } from 'class-validator';

export class CreateLoanDto {
  @IsString({ message: 'le titre est obligatoire' })
  @IsNotEmpty({ message: 'le titre est obligatoire' })
  title: string;

  @IsString({ message: "l'emprunteur est obligatoire" })
  @IsNotEmpty({ message: "l'emprunteur est obligatoire" })
  borrower: string;

  @IsISO8601({ strict: true }, { message: 'la date doit être au format AAAA-MM-JJ' })
  dueDate: string;

  @IsOptional()
  @IsBoolean({ message: 'returned doit valoir true ou false' })
  returned?: boolean = false;
}
```

`src/main.ts` :

```typescript
import { ValidationPipe } from '@nestjs/common';
import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module.js';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, stopAtFirstError: true }));
  await app.listen(process.env.PORT ?? 3051);
}
await bootstrap();
```

Les fichiers complets, écrits par une commande :

```bash
cd ~/byte-layers/node/loans-nest
mkdir -p src src/loans/dto
cat > src/loans/dto/create-loan.dto.ts <<'EOF'
import { IsBoolean, IsISO8601, IsNotEmpty, IsOptional, IsString } from 'class-validator';

export class CreateLoanDto {
  @IsString({ message: 'le titre est obligatoire' })
  @IsNotEmpty({ message: 'le titre est obligatoire' })
  title: string;

  @IsString({ message: "l'emprunteur est obligatoire" })
  @IsNotEmpty({ message: "l'emprunteur est obligatoire" })
  borrower: string;

  @IsISO8601({ strict: true }, { message: 'la date doit être au format AAAA-MM-JJ' })
  dueDate: string;

  @IsOptional()
  @IsBoolean({ message: 'returned doit valoir true ou false' })
  returned?: boolean = false;
}
EOF
cat > src/main.ts <<'EOF'
import { ValidationPipe } from '@nestjs/common';
import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module.js';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, stopAtFirstError: true }));
  await app.listen(process.env.PORT ?? 3051);
}
await bootstrap();
EOF
```
````
