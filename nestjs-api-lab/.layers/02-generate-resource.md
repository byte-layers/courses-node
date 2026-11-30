---
title: "02 - Générer la ressource loans et la route de santé"
description: "Générer avec nest g resource le module, le contrôleur, le service et les DTO de la ressource loans, lire ce que la CLI a écrit, puis remplacer l'exemple Hello World par une route /health."
---

Une API Nest se range par **ressource** : pour les emprunts, un module `LoansModule` qui regroupe le contrôleur et le service de `/loans`. La CLI génère ces fichiers d'un coup, avec cinq routes CRUD qui répondent encore du texte. Le serveur lancé à l'étape 01 tourne toujours et recompile à chaque changement.

## 02.1 - La ressource loans, générée

<!-- goal: create -->

🚧 **À faire** : dans le dossier du projet, générez la ressource `loans` avec la CLI, **`npx nest g resource loans --type rest --crud --no-spec`**. Ce n'est pas un bloc ▶ : tapez-la vous-même, c'est le geste quotidien d'un projet Nest.

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `npx nest` | la CLI de Nest, installée cette fois dans le projet (`node_modules/.bin/nest`) |
> | `g resource loans` | génère (`g`) une ressource nommée `loans` |
> | `--type rest` | une API REST, plutôt que GraphQL ou des micro-services |
> | `--crud` | avec les cinq routes CRUD et leurs DTO |
> | `--no-spec` | sans fichiers de tests unitaires ; les tests e2e viendront à l'étape 07 |

La CLI crée le dossier `src/loans`, installe le paquet `@nestjs/mapped-types` et ajoute `LoansModule` aux `imports` de `src/app.module.ts` :

| Fichier | Rôle |
|---|---|
| `loans.module.ts` | le module de la ressource : son contrôleur et son service |
| `loans.controller.ts` | le **contrôleur** : une méthode par route, `@Get()`, `@Post()`, `@Patch(':id')`… |
| `loans.service.ts` | le **service** : la logique, appelée par le contrôleur ; pour l'instant, des phrases |
| `dto/create-loan.dto.ts`, `dto/update-loan.dto.ts` | les **DTO** (objets de transfert) : la forme des corps reçus, vides pour l'instant |
| `entities/loan.entity.ts` | la forme d'un emprunt, vide pour l'instant |

Le contrôleur reçoit le service dans son **constructeur** : `constructor(private readonly loansService: LoansService)`. Vous ne créez jamais le service vous-même : Nest le crée une fois et le passe au contrôleur, c'est l'**injection de dépendances**.

Les routes répondent déjà, avec le texte du service :

```bash
curl http://localhost:3051/loans
```

La réponse est `This action returns all loans`. Notez deux choix de la CLI que le lab changera à l'étape 04 : la modification se fait par `PATCH` (un remplacement partiel), et l'identifiant est converti avec `+id`, sans vérifier que c'est un nombre.

```verify
cd ~/byte-layers/node/loans-nest 2>/dev/null || { echo "Le dossier ~/byte-layers/node/loans-nest n'existe pas : reprenez l'étape 01."; exit 1; }
T=$(mktemp -d)
[ -f src/loans/loans.controller.ts ] || { echo "src/loans/loans.controller.ts n'existe pas : générez la ressource avec npx nest g resource loans."; rm -rf "$T"; exit 1; }
npx nest build > "$T/build" 2>&1 || { echo "Le projet ne compile pas :"; grep -m 5 'error' "$T/build" || tail -n 5 "$T/build"; rm -rf "$T"; exit 1; }
PORT=3059 LOANS_FILE="$T/loans.json" node dist/main.js > "$T/log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null; rm -rf "$T"' EXIT
B=http://localhost:3059
for i in $(seq 1 50); do curl -s -o /dev/null "$B/" && break; sleep 0.2; done
curl -s -o /dev/null "$B/" || { echo "L'API ne démarre pas (le contrôle compile le projet et lance sa propre copie sur le port 3059) :"; tail -n 5 "$T/log"; exit 1; }
grep -q 'LoansModule' src/app.module.ts || { echo "LoansModule n'est pas importé dans src/app.module.ts."; exit 1; }
R=$(curl -s "$B/loans")
echo "$R" | grep -q 'This action returns all loans' || { echo "GET /loans répond « $R » : on attend la phrase du service généré, This action returns all loans."; exit 1; }
echo "La ressource loans est générée, et GET /loans répond."
```

````solution
La commande :

```bash
cd ~/byte-layers/node/loans-nest && npx nest g resource loans --type rest --crud --no-spec
```
````

## 02.2 - Une route /health à la place de l'exemple

<!-- goal: implement -->

L'exemple `Hello World!` ne sert plus. Une API expose souvent une route de santé, `GET /health`, qui répond `{ "status": "ok" }` : faites-la dans `AppController`. Une méthode de contrôleur qui **rend un objet** produit une réponse JSON, sans appel à `res.json` : Nest s'en charge.

🚧 **À écrire** :

- dans `src/app.controller.ts`, remplacez la route de l'exemple par la route de santé, et retirez ce qui ne sert plus (le service de l'exemple n'a plus de raison d'être injecté) ;
- dans `src/app.module.ts`, retirez `AppService` ;
- supprimez `src/app.service.ts` et `src/app.controller.spec.ts`, qui testait l'exemple.

📖 [Nest : contrôleurs et routes](https://docs.nestjs.com/controllers#routing) · [Nest : les modules](https://docs.nestjs.com/modules#feature-modules)

```hint
La méthode : `@Get('health') health() { return { status: 'ok' }; }`, à la place de `getHello`, et plus de constructeur ni d'import d'`AppService`. Le décorateur prend le chemin, relatif à celui du contrôleur : `@Controller()` n'a pas de préfixe, donc `@Get('health')` répond sur `/health`. Le module garde `controllers: [AppController]` et `imports: [LoansModule]`.
```

Une route inconnue répond déjà en JSON, sans rien écrire : `curl http://localhost:3051/` rend `{"message":"Cannot GET /","error":"Not Found","statusCode":404}`. Avec Express, il faut un middleware final pour cela.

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
[ -f src/app.service.ts ] && { echo "src/app.service.ts existe encore : supprimez-le, avec src/app.controller.spec.ts."; exit 1; }
[ -f src/app.controller.spec.ts ] && { echo "src/app.controller.spec.ts existe encore : il teste l'exemple supprimé, supprimez-le."; exit 1; }
H=$(curl -s "$B/health")
echo "$H" | grep -q '"status":"ok"' || { echo "GET /health répond « $H » : on attend {\"status\":\"ok\"}."; exit 1; }
C=$(curl -s -o /dev/null -w '%{http_code}' "$B/")
[ "$C" = "404" ] || { echo "GET / répond $C : l'exemple Hello World est-il retiré ?"; exit 1; }
echo "GET /health répond, et l'exemple a disparu."
```

````solution
`src/app.controller.ts` :

```typescript
import { Controller, Get } from '@nestjs/common';

@Controller()
export class AppController {
  @Get('health')
  health() {
    return { status: 'ok' };
  }
}
```

`src/app.module.ts` :

```typescript
import { Module } from '@nestjs/common';
import { AppController } from './app.controller.js';
import { LoansModule } from './loans/loans.module.js';

@Module({
  imports: [LoansModule],
  controllers: [AppController],
})
export class AppModule {}
```

Puis, dans le terminal : `rm src/app.service.ts src/app.controller.spec.ts`.

Les fichiers complets, écrits par une commande :

```bash
cd ~/byte-layers/node/loans-nest
mkdir -p src
cat > src/app.controller.ts <<'EOF'
import { Controller, Get } from '@nestjs/common';

@Controller()
export class AppController {
  @Get('health')
  health() {
    return { status: 'ok' };
  }
}
EOF
cat > src/app.module.ts <<'EOF'
import { Module } from '@nestjs/common';
import { AppController } from './app.controller.js';
import { LoansModule } from './loans/loans.module.js';

@Module({
  imports: [LoansModule],
  controllers: [AppController],
})
export class AppModule {}
EOF
rm -f src/app.service.ts src/app.controller.spec.ts
```
````
