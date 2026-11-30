---
title: "08 - Le bilan : ce qu'il a fallu choisir et assembler"
description: "Le tableau de chaque besoin de l'API, de la brique choisie pour y répondre et des autres choix possibles ; ce qu'Express fournit et ce qu'il laisse ; le récap du lab et le nettoyage."
---

L'API est finie : cinq routes, validées, ouvertes à un seul front, journalisées, lintées et testées. Il reste à regarder **comment** elle s'est construite : chaque besoin a demandé une décision, et souvent une dépendance.

## Le tableau des choix

Voici ce que vous avez dû choisir et assembler, étape par étape :

| Besoin | Brique choisie | Type | Autres choix courants |
|---|---|---|---|
| router les requêtes, lire le JSON | **Express 5** | dépendance | Fastify, Koa, Hono, le module `http` seul |
| accès aux données | un **repository** écrit à la main, sur un fichier JSON | votre code | SQLite avec `node:sqlite`, Knex, Prisma, Drizzle, TypeORM |
| validation des corps | **zod** et un middleware `validate` écrit à la main | dépendance + votre code | Valibot, Joi, Ajv (JSON Schema), express-validator |
| format des erreurs | un **gestionnaire d'erreurs** à quatre paramètres | votre code | http-errors, un format standard comme `application/problem+json` |
| CORS | **cors** | dépendance | écrire les en-têtes à la main |
| journal des requêtes | **morgan** | dépendance | pino et pino-http, winston |
| lint | **ESLint**, `@eslint/js`, `globals` | dépendances de développement | Biome, oxlint |
| tests | **node:test** et `fetch` | fourni par Node | Vitest, Jest, supertest |
| documentation de l'API | rien | — | swagger-jsdoc et swagger-ui-express, un fichier OpenAPI écrit à la main |
| structure des dossiers | `src/app.js`, `server.js`, un fichier par rôle | votre décision | aucune imposée |

Comptez : quatre dépendances, trois dépendances de développement, et cinq décisions qui ne sont écrites nulle part ailleurs que dans votre code. Rien de cela n'est mauvais : c'est le contrat d'Express, un **noyau minimal** qu'on complète. Une API Express en vaut une autre par son code, pas par le cadre ; deux équipes qui partent d'Express n'aboutissent presque jamais à la même structure.

| Express vous donne | Express vous laisse |
|---|---|
| le routage, `express.Router` | la validation |
| la lecture d'un corps JSON | le format des erreurs, au-delà d'une page HTML |
| les middlewares et leur ordre | CORS, le journal, la sécurité des en-têtes |
| les promesses rejetées transmises au gestionnaire d'erreurs | l'accès aux données |
| | la structure des dossiers, le lint, les tests, la documentation |

Un **framework** comme NestJS fait le pari inverse : il fixe la structure (modules, contrôleurs, services), fournit la validation, la documentation OpenAPI et un lanceur de tests, et génère le squelette en une commande. Le lab [La même API avec NestJS](https://byte-layers.com/fr/labs/nestjs-api-lab) refait cette API, mêmes routes et même ressource, et compare les deux point par point. Le bit [NestJS : modules, contrôleurs, services et injection](https://byte-layers.com/fr/bits/nestjs-intro) en donne les idées.

L'autre extrême est le dépôt [todo-api](https://github.com/byte-layers/todo-api) : une API complète avec le seul module `http` de Node, sans aucune dépendance. Ouvrez son routeur, et comparez-le à votre `loans-router.js` : ce qu'Express vous a épargné saute aux yeux.

📖 [Express : la liste des middlewares maintenus par l'équipe](https://expressjs.com/en/resources/middleware/) · [Express : bonnes pratiques de production, la sécurité](https://expressjs.com/en/advanced/best-practice-security/)

## Récap

- **Express 5** route les requêtes et lit le JSON ; le reste est à choisir : ici **zod**, **cors**, **morgan** et **ESLint**, une dépendance par besoin, plus **node:test** fourni par Node.
- La **couche d'accès aux données** est un repository écrit à la main : les routes l'appellent sans savoir que les emprunts sont dans un fichier JSON, qu'on pourra remplacer par une base.
- Un middleware de **validation** refuse un corps invalide en `400`, champ par champ, et ne laisse passer que les données nettoyées par le schéma.
- Le **gestionnaire d'erreurs** a quatre paramètres, se place en dernier, et répond en JSON sans montrer la pile.
- **CORS** se règle sur l'origine exacte du front ; la pré-vérification `OPTIONS` répond `204`.
- Séparer `app.js` de `server.js` permet de tester l'application sur un **port libre**, avec un fichier de données temporaire.

Suite : le lab [La même API avec NestJS](https://byte-layers.com/fr/labs/nestjs-api-lab), ou le front qui consomme cette API, [Un front sans framework pour l'API des emprunts](https://byte-layers.com/fr/labs/vanilla-front-lab) : son étape finale vous fait brancher votre propre API, sur le port 3050.

## Nettoyage

Arrêtez le serveur avec **Ctrl+C** dans son terminal. Si vous gardez l'API pour le lab du front, n'effacez rien. Sinon, supprimez le dossier du lab :

```exec
rm -rf ~/byte-layers/node/loans-express
```
