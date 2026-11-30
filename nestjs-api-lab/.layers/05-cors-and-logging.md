---
title: "05 - Ajouter CORS et un journal des requêtes"
description: "Autoriser le front de http://localhost:3053 avec app.enableCors, sans installer de paquet, puis écrire un middleware Nest qui journalise chaque requête avec le Logger du framework, et l'appliquer à toutes les routes depuis le module racine."
---

Un front servi sur un autre port, par exemple `http://localhost:3053`, sera bloqué par son navigateur tant que l'API n'envoie pas les en-têtes **CORS**. Avec Express, il faut installer le paquet `cors` ; Nest l'embarque déjà, derrière une méthode de l'application. Pour le journal, en revanche, Nest n'a pas de journal des requêtes tout fait : vous écrivez un **middleware**, à la manière de Nest.

## 05.1 - Autoriser le front avec enableCors

<!-- goal: configure -->

`app.enableCors(options)` prend les mêmes options que le paquet `cors` d'Express, qu'il utilise en coulisse : `origin` fixe l'origine autorisée.

🚧 **À écrire** : dans `src/main.ts`, autorisez la seule origine du front, `http://localhost:3053`, juste après la création de `app`.

📖 [Nest : activer CORS](https://docs.nestjs.com/security/cors#getting-started)

```hint
La ligne : `app.enableCors({ origin: 'http://localhost:3053' });`, sans barre finale à l'origine.
```

Simulez la pré-vérification qu'un navigateur envoie avant un `PUT` :

```bash
curl -i -X OPTIONS http://localhost:3051/loans/1 -H "Origin: http://localhost:3053" -H "Access-Control-Request-Method: PUT" -H "Access-Control-Request-Headers: content-type"
```

`204 No Content`, avec `Access-Control-Allow-Origin: http://localhost:3053` et les méthodes autorisées : la réponse du paquet `cors` d'Express, puisque c'est lui qui répond.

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
A=$(curl -s -D - -o /dev/null "$B/loans" -H "Origin: http://localhost:3053" | tr -d '\r' | grep -i '^access-control-allow-origin:' | cut -d' ' -f2)
[ "$A" = "http://localhost:3053" ] || { echo "Une requête de l'origine http://localhost:3053 reçoit Access-Control-Allow-Origin « $A » : on attend exactement http://localhost:3053. app.enableCors({ origin: … }) est-il dans main.ts ?"; exit 1; }
O=$(curl -s -D - -o /dev/null "$B/loans" -H "Origin: http://localhost:4000" | tr -d '\r' | grep -i '^access-control-allow-origin:' | cut -d' ' -f2)
[ -z "$O" ] || [ "$O" = "http://localhost:3053" ] || { echo "L'origine http://localhost:4000 est autorisée ($O) : réglez origin sur la seule origine du front."; exit 1; }
P=$(curl -s -D - -o /dev/null -X OPTIONS "$B/loans/1" -H "Origin: http://localhost:3053" -H "Access-Control-Request-Method: PUT" -H "Access-Control-Request-Headers: content-type" | tr -d '\r')
echo "$P" | head -1 | grep -q ' 204' || { echo "La pré-vérification OPTIONS répond « $(echo "$P" | head -1) » : on attend 204."; exit 1; }
echo "L'API autorise le front de http://localhost:3053, et lui seul."
```

````solution
`src/main.ts` :

```typescript
import { ValidationPipe } from '@nestjs/common';
import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module.js';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.enableCors({ origin: 'http://localhost:3053' });
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, stopAtFirstError: true }));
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
import { AppModule } from './app.module.js';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.enableCors({ origin: 'http://localhost:3053' });
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, stopAtFirstError: true }));
  await app.listen(process.env.PORT ?? 3051);
}
await bootstrap();
EOF
```
````

## 05.2 - Un middleware de journal

<!-- goal: implement, configure -->

Un middleware Nest est une **classe** marquée `@Injectable()`, qui implémente l'interface `NestMiddleware` : sa méthode `use(req, res, next)` a la même signature qu'un middleware Express. Pour écrire dans le terminal, Nest fournit **`Logger`** : `new Logger('HTTP')` préfixe chaque ligne du contexte `[HTTP]`, avec la date et le niveau, comme les lignes du démarrage.

Le journal doit connaître le statut de la réponse, qui n'existe pas encore quand la requête arrive : on écoute l'événement `finish` de la réponse, émis quand elle est partie.

🚧 **À écrire** : créez `src/request-logger.middleware.ts` avec le squelette suivant, et complétez le `TODO`.

```typescript
import { Injectable, Logger, NestMiddleware } from '@nestjs/common';
import type { NextFunction, Request, Response } from 'express';

@Injectable()
export class RequestLoggerMiddleware implements NestMiddleware {
  private readonly logger = new Logger('HTTP');

  use(req: Request, res: Response, next: NextFunction) {
    const start = Date.now();
    // TODO : à l'événement 'finish' de res, écrire avec this.logger.log
    //        la méthode, req.originalUrl, res.statusCode et la durée en ms
    next();
  }
}
```

Un middleware ne s'applique pas tout seul : le module qui le déclare implémente l'interface `NestModule`, et sa méthode `configure(consumer)` l'applique à des routes. Dans `src/app.module.ts`, faites implémenter `NestModule` à `AppModule`, et appliquez votre middleware à **toutes** les routes dans sa méthode `configure`. Le chemin qui désigne toutes les routes, avec le routeur d'Express 5, est un joker nommé : `'*path'`.

📖 [Nest : les middlewares](https://docs.nestjs.com/middleware#applying-middleware) · [Nest : le `Logger` intégré](https://docs.nestjs.com/application/logger#using-the-logger-for-application-logging)

```hint
`` res.on('finish', () => { this.logger.log(`${req.method} ${req.originalUrl} ${res.statusCode} ${Date.now() - start} ms`); }); ``. Dans le module, les imports de `@nestjs/common` deviennent `MiddlewareConsumer, Module, NestModule`, et la classe s'écrit `export class AppModule implements NestModule { configure(consumer: MiddlewareConsumer) { … } }`. La méthode du module : `configure(consumer: MiddlewareConsumer) { consumer.apply(RequestLoggerMiddleware).forRoutes('*path'); }`.
```

Lancez une requête vers un emprunt qui n'existe pas, puis regardez le terminal du serveur :

```bash
curl -s http://localhost:3051/loans/999
```

Une ligne s'ajoute, au format des journaux de Nest : `[Nest] 41210  - 30/11/2026 10:42:07     LOG [HTTP] GET /loans/999 404 2 ms`.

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
grep -q 'RequestLoggerMiddleware' src/app.module.ts || { echo "src/app.module.ts n'applique pas RequestLoggerMiddleware : consumer.apply(…).forRoutes('*path')."; exit 1; }
curl -s -o /dev/null "$B/loans/999"
sleep 0.5
grep -q 'GET /loans/999 404' "$T/log" || { echo "La copie de l'API lancée par ce contrôle, sur le port 3059, n'a pas journalisé « GET /loans/999 404 ». Son terminal :"; tail -n 20 "$T/log"; exit 1; }
echo "Chaque requête laisse une ligne [HTTP] dans le terminal du serveur."
```

````solution
`src/request-logger.middleware.ts` :

```typescript
import { Injectable, Logger, NestMiddleware } from '@nestjs/common';
import type { NextFunction, Request, Response } from 'express';

@Injectable()
export class RequestLoggerMiddleware implements NestMiddleware {
  private readonly logger = new Logger('HTTP');

  use(req: Request, res: Response, next: NextFunction) {
    const start = Date.now();
    res.on('finish', () => {
      this.logger.log(`${req.method} ${req.originalUrl} ${res.statusCode} ${Date.now() - start} ms`);
    });
    next();
  }
}
```

`src/app.module.ts` :

```typescript
import { MiddlewareConsumer, Module, NestModule } from '@nestjs/common';
import { AppController } from './app.controller.js';
import { LoansModule } from './loans/loans.module.js';
import { RequestLoggerMiddleware } from './request-logger.middleware.js';

@Module({
  imports: [LoansModule],
  controllers: [AppController],
})
export class AppModule implements NestModule {
  configure(consumer: MiddlewareConsumer) {
    consumer.apply(RequestLoggerMiddleware).forRoutes('*path');
  }
}
```

Les fichiers complets, écrits par une commande :

```bash
cd ~/byte-layers/node/loans-nest
mkdir -p src
cat > src/request-logger.middleware.ts <<'EOF'
import { Injectable, Logger, NestMiddleware } from '@nestjs/common';
import type { NextFunction, Request, Response } from 'express';

@Injectable()
export class RequestLoggerMiddleware implements NestMiddleware {
  private readonly logger = new Logger('HTTP');

  use(req: Request, res: Response, next: NextFunction) {
    const start = Date.now();
    res.on('finish', () => {
      this.logger.log(`${req.method} ${req.originalUrl} ${res.statusCode} ${Date.now() - start} ms`);
    });
    next();
  }
}
EOF
cat > src/app.module.ts <<'EOF'
import { MiddlewareConsumer, Module, NestModule } from '@nestjs/common';
import { AppController } from './app.controller.js';
import { LoansModule } from './loans/loans.module.js';
import { RequestLoggerMiddleware } from './request-logger.middleware.js';

@Module({
  imports: [LoansModule],
  controllers: [AppController],
})
export class AppModule implements NestModule {
  configure(consumer: MiddlewareConsumer) {
    consumer.apply(RequestLoggerMiddleware).forRoutes('*path');
  }
}
EOF
```
````
