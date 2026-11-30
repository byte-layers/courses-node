---
title: "01 - Créer le projet avec la CLI de Nest"
description: "Vérifier la version de Node, générer le projet avec la CLI de NestJS 12, faire le tour des fichiers créés, régler le port 3051 et démarrer le serveur en mode surveillance."
---

Un projet Express part d'un dossier vide et d'un `npm init`. Avec Nest, une commande de la **CLI** (`@nestjs/cli`) génère un projet complet : TypeScript configuré, structure de dossiers, scripts, lint, tests. La première section est un **support** : chaque bloc se lance avec ▶. La seconde est un **objectif**.

## 01.1 - Générer le projet

Les générateurs de la CLI de Nest 12 refusent de tourner sur un Node trop ancien : il faut Node 24.15 ou plus (ou 22.22.3 ou plus). Affichez votre version :

```exec
node -v
```

Si elle est plus ancienne, installez Node 24 (LTS) depuis nodejs.org, ou avec nvm : `nvm install 24`.

Générez le projet. `npx` télécharge la CLI le temps de la commande, sans l'installer pour tout le système ; la commande crée le dossier `loans-nest` et installe ses dépendances, ce qui prend une minute environ :

```exec
mkdir -p ~/byte-layers/node && cd ~/byte-layers/node && npx -y @nestjs/cli@12 new loans-nest --package-manager npm --skip-git --no-observe --skip-skills
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `npx -y @nestjs/cli@12` | lance la CLI de Nest en version 12, téléchargée au besoin (`-y` accepte le téléchargement) |
> | `new loans-nest` | génère un projet dans le dossier `loans-nest` |
> | `--package-manager npm` | installe les dépendances avec npm, sans poser la question |
> | `--skip-git` | ne crée pas de dépôt Git dans le dossier |
> | `--no-observe` | n'installe pas `@nestjs/observe`, un service de télémétrie en ligne dont le lab n'a pas besoin |
> | `--skip-skills` | n'ajoute pas les fichiers de consignes pour les assistants de code |

La CLI affiche chaque fichier créé (`CREATE loans-nest/src/main.ts`…), puis `Successfully created project loans-nest`. Ouvrez le dossier dans votre éditeur :

| Fichier | Rôle |
|---|---|
| `src/main.ts` | le point d'entrée : crée l'application à partir du module racine, et la met en écoute |
| `src/app.module.ts` | le **module racine** : la liste des contrôleurs, des services et des autres modules de l'application |
| `src/app.controller.ts`, `src/app.service.ts` | un exemple : `GET /` qui répond `Hello World!` |
| `src/app.controller.spec.ts`, `test/app.e2e-spec.ts` | un test unitaire et un test **e2e** de l'exemple, lancés par **Vitest** |
| `nest-cli.json` | la configuration de la CLI : dossier des sources, options de compilation |
| `tsconfig.json`, `.oxlintrc.json`, `.prettierrc` | TypeScript, le linter **oxlint**, le formateur Prettier |
| `AGENTS.md` | des consignes pour les assistants de code ; il mentionne aussi des services payants de Nest, inutiles ici |

Le projet est en **modules ES** : `"type": "module"` dans le `package.json`, et les imports relatifs finissent par `.js`, même depuis un fichier `.ts` (`import { AppModule } from './app.module.js'`). C'est le nom du fichier **compilé** que Node chargera.

```acknowledge
Le projet est généré, et j'ai fait le tour de ses fichiers
```

## 01.2 - Régler le port et démarrer le serveur

<!-- goal: run -->

Ouvrez `src/main.ts` : la fonction `bootstrap` crée l'application avec `NestFactory.create(AppModule)`, puis appelle `app.listen` sur le port de la variable `PORT`, 3000 par défaut. Le lab utilise le port 3051.

🚧 **À écrire** : dans `src/main.ts`, faites écouter l'application sur le port **3051** par défaut, en gardant la variable `PORT` quand elle existe : les contrôles s'en servent pour lancer leur propre copie.

📖 [Nest : premiers pas, le fichier `main.ts`](https://docs.nestjs.com/first-steps#setup)

```hint
Une seule valeur change, dans l'appel à `app.listen` : `process.env.PORT ?? 3051`.
```

Le script `start:dev` compile le projet et relance le serveur à chaque fichier enregistré, comme `node --watch`. Ouvrez un **second terminal** : le bloc suivant reste occupé tant que l'API tourne. **Copiez-le** dans ce terminal.

```bash
cd ~/byte-layers/node/loans-nest && npm run start:dev
```

Le terminal affiche la compilation (`Found 0 errors. Watching for file changes.`), puis les lignes du démarrage, dont `Nest application successfully started`. Dans l'autre terminal :

```bash
curl -i http://localhost:3051
```

La réponse est `HTTP/1.1 200 OK` et `Hello World!`, avec l'en-tête `X-Powered-By: Express` : sous Nest, c'est bien Express qui répond.

Le contrôle suivant compile le projet et lance **sa propre copie** de l'API sur le port 3059, le temps de ses requêtes : votre serveur du port 3051 peut continuer de tourner.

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
grep -q '3051' src/main.ts || { echo "src/main.ts n'utilise pas le port 3051 : remplacez 3000 par 3051 dans app.listen."; exit 1; }
grep -q 'process.env.PORT' src/main.ts || { echo "src/main.ts ne lit plus la variable PORT : gardez process.env.PORT ?? 3051."; exit 1; }
R=$(curl -s -D - "$B/")
echo "$R" | grep -q 'Hello World!' || { echo "GET / ne répond pas Hello World! : $R"; exit 1; }
echo "L'application Nest démarre, et écoute par défaut sur le port 3051."
```

````solution
`src/main.ts` :

```typescript
import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module.js';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  await app.listen(process.env.PORT ?? 3051);
}
await bootstrap();
```

Le fichier complet, écrit par une commande :

```bash
cd ~/byte-layers/node/loans-nest
mkdir -p src
cat > src/main.ts <<'EOF'
import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module.js';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  await app.listen(process.env.PORT ?? 3051);
}
await bootstrap();
EOF
```
````
