---
title: "08 - Express et NestJS, point par point"
description: "La comparaison, besoin par besoin, de l'API des emprunts écrite avec Express et avec NestJS : ce que le framework apporte, ce qu'il impose, et ce qu'il laisse encore à votre charge ; le récap, la suite vers les micro-services, et le nettoyage."
---

Les deux API répondent aux mêmes routes, avec les mêmes codes. Le chemin pour y arriver diffère à chaque étape. Si vous n'avez pas fait le lab [Une API CRUD avec Express, brique par brique](https://byte-layers.com/fr/labs/express-api-lab), la colonne Express dit ce qu'il y demande.

## La comparaison

| Besoin | Express | NestJS |
|---|---|---|
| démarrer un projet | `npm init`, `npm install express`, deux fichiers écrits | `nest new` : TypeScript, structure, lint, tests, prêts |
| langage | JavaScript, modules ES | TypeScript, modules ES, compilé dans `dist/` |
| structure | libre : vous avez choisi `app.js`, `server.js`, un routeur | imposée : module, contrôleur, service, DTO, générés par `nest g resource` |
| routes | `router.get('/:id', fonction)` | méthodes décorées : `@Get(':id')` |
| identifiant de chemin | `Number(req.params.id)`, sans contrôle | `ParseIntPipe` : `400` si ce n'est pas un nombre |
| réponse JSON | `res.json(…)`, `res.status(201)` | la méthode rend un objet ; `201` par défaut pour un `POST`, `@HttpCode(204)` |
| route inconnue, JSON mal formé | un middleware 404 et un gestionnaire d'erreurs, écrits à la main | réponses JSON par défaut |
| emprunt inconnu | `return res.status(404).json(…)` dans chaque route | `throw new NotFoundException(…)` dans le service |
| validation | zod + un middleware `validate` à vous | class-validator + `ValidationPipe`, fourni |
| nettoyage du corps | `.trim()` de zod : `"  "` est refusé | pas de `trim` : `"  "` passe `@IsNotEmpty` ; il faudrait un `@Transform` |
| format de la date | `z.iso.date()` : `AAAA-MM-JJ` seulement | `@IsISO8601` : accepte aussi une date et une heure |
| champ inconnu | retiré, parce que `req.body = result.data` | retiré par `whitelist: true` |
| accès aux données | un module repository, des fonctions | un service, une classe injectée par Nest |
| CORS | `npm install cors`, `app.use(cors(…))` | `app.enableCors(…)`, le même paquet embarqué |
| journal des requêtes | `npm install morgan`, une ligne | un middleware à écrire, avec le `Logger` de Nest |
| documentation | rien ; à écrire ou à annoter | `@nestjs/swagger` et son plugin : générée depuis le code |
| lint | ESLint à installer et configurer | oxlint, installé et configuré par la CLI |
| tests | `node:test`, `fetch`, un port libre | Vitest, supertest, `@nestjs/testing`, installés |
| dépendances directes | 4, et 3 de développement | 9, et 16 de développement, dont la CLI et TypeScript |

Ce que Nest **apporte** : une structure commune (deux projets Nest se ressemblent, un nouveau venu s'y retrouve), des réponses d'erreur correctes par défaut, la validation et la documentation branchées, l'injection de dépendances qui rend chaque service remplaçable dans un test. Ce qu'il **impose** : TypeScript et une compilation, des décorateurs partout, une façon de faire pour chaque chose (le journal passe par un middleware de classe, pas par une ligne), et plus de dépendances. Ce qu'il **laisse** : l'accès aux données reste votre code, dans le service ; Nest propose des modules pour les bases (`@nestjs/typeorm` et d'autres), sans les imposer.

Ni l'un ni l'autre n'est « le bon » : Express convient à une petite API ou à qui veut tout choisir ; Nest paie sa structure dès que l'application grossit ou que l'équipe s'agrandit.

📖 [Nest : la vue d'ensemble de la documentation](https://docs.nestjs.com/) · [Nest : les modules](https://docs.nestjs.com/modules)

## Récap

- La **CLI** génère le projet (`nest new`) et chaque ressource (`nest g resource`) : module, contrôleur, service, DTO.
- Un **contrôleur** reçoit les requêtes par des méthodes décorées ; un **service**, injecté dans son constructeur, porte la logique et lève des **exceptions HTTP** comme `NotFoundException`.
- Un **DTO** décrit un corps valide avec les décorateurs de **class-validator** ; `ValidationPipe`, activé dans `main.ts`, refuse le reste en `400`. Un **pipe** de paramètre comme `ParseIntPipe` convertit et contrôle `:id`.
- CORS s'active avec `app.enableCors` ; un **middleware** Nest est une classe, appliquée par le module avec `consumer.apply(…).forRoutes(…)`.
- `@nestjs/swagger` sert la documentation sur `/api`, et son **plugin** décrit les DTO depuis leurs types.
- Un test e2e construit l'application avec `@nestjs/testing` ; ce que `main.ts` configure doit y être refait.

Suite : le lab [Micro-services avec NestJS : construire Hopla](https://byte-layers.com/fr/labs/hopla-microservices) découpe une application Nest en plusieurs services qui communiquent. Pour un front qui consomme cette API, le lab [Un front sans framework pour l'API des emprunts](https://byte-layers.com/fr/labs/vanilla-front-lab) : son étape finale vous fait brancher votre API Nest, sur le port 3051.

## Nettoyage

Arrêtez le serveur avec **Ctrl+C** dans son terminal. Si vous gardez l'API pour le lab du front, n'effacez rien. Sinon, supprimez le dossier du lab :

```exec
rm -rf ~/byte-layers/node/loans-nest
```
