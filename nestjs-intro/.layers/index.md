---
title: "NestJS : modules, contrôleurs, services et injection"
description: "NestJS est un framework Node qui impose une organisation : des modules, des contrôleurs qui reçoivent les requêtes par décorateurs, des services injectés qui font le travail, des pipes qui valident avant l'appel et des exceptions qui deviennent des réponses HTTP. Ce que Nest décide pour vous, et ce qu'il vous laisse."
tags:
  - bit
  - nodejs
  - nestjs
  - api
  - typescript
difficulty: intermediate
duration: 15
requires: "0.9.0"
contract:
  goal: "Comprendre l'organisation d'une application NestJS : modules, contrôleurs, services, injection."
  level: intermediate
  profile: [learner, professional]
  knows: ["une API écrite avec Express : routes, middlewares, req.params, req.body", "les bases de TypeScript : types, classes", "les verbes et codes d'une API REST"]
  subject: ["NestJS", "module", "contrôleur", "service (provider)", "injection de dépendances", "décorateur", "pipe", "exception HTTP"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

**NestJS** (ou Nest) est un framework pour écrire des serveurs Node en TypeScript. Là où Express vous laisse organiser le code comme vous voulez, Nest impose une structure : des **modules**, des **contrôleurs** qui reçoivent les requêtes, des **services** qui font le travail, reliés par l'**injection de dépendances**. Vous saurez lire un projet Nest, dire où se trouve chaque chose, et ce que le framework fait à votre place entre la requête et votre code.

**Prérequis** : une API écrite avec Express, ce qu'enseignent le bit [Express : routes, middlewares, vues et formulaires](https://byte-layers.com/fr/bits/express-basics) et le lab [Une API CRUD avec Express, brique par brique](https://byte-layers.com/fr/labs/express-api-lab) ; les classes de TypeScript, dont le bit [TypeScript lancé par Node : des types effacés, pas vérifiés](https://byte-layers.com/fr/bits/node-typescript) donne l'essentiel.

# NestJS

Nest est né en 2017 de ce constat : sur un gros projet Express, chaque équipe réinvente sa structure (où mettre les routes, la validation, l'accès aux données), et un nouveau venu doit tout réapprendre. Nest reprend les idées d'Angular côté serveur : des classes, des **décorateurs** (`@Controller()`, `@Get()`), une organisation identique d'un projet à l'autre. Dessous, le serveur HTTP reste Express, ou Fastify si vous le choisissez.

## Une structure imposée : modules, contrôleurs, services

Une application Nest est un arbre de **modules**. Le module racine, `AppModule`, importe un module par partie du métier ; chaque module déclare ses contrôleurs et ses services :

```scene
lesson: assets/nest.scene.json
step: structure
```

La commande `nest g resource loans` de la CLI de Nest crée d'un coup un module d'emprunts complet ; voici les fichiers qu'elle écrit, et le rôle de chacun :

| Fichier | Ce qu'il contient |
|---|---|
| `src/main.ts` | le démarrage : crée l'application à partir de `AppModule` et la met en écoute |
| `src/app.module.ts` | le module racine, qui importe `LoansModule` |
| `src/loans/loans.module.ts` | le module des emprunts : `controllers: [LoansController]`, `providers: [LoansService]` |
| `src/loans/loans.controller.ts` | les routes HTTP de `/loans` |
| `src/loans/loans.service.ts` | le métier et l'accès aux données |
| `src/loans/dto/create-loan.dto.ts` | la forme du corps attendu, un **DTO** (*Data Transfer Object*) |

## Le contrôleur : des routes écrites en décorateurs

Un **contrôleur** est une classe dont les méthodes répondent aux requêtes. Les décorateurs remplacent `app.get('/loans/:id', …)` d'Express : `@Controller('loans')` donne le préfixe, `@Get(':id')` la route, `@Param('id')` et `@Body()` extraient les données de la requête.

```scene
lesson: assets/nest.scene.json
step: controller
```

Voici deux routes du contrôleur des emprunts : la lecture d'un emprunt et la création :

```typescript
@Controller('loans')
export class LoansController {
  constructor(private readonly loansService: LoansService) {}

  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number) {
    return this.loansService.findOne(id);
  }

  @Post()
  create(@Body() createLoanDto: CreateLoanDto) {
    return this.loansService.create(createLoanDto);
  }
}
```

La méthode **renvoie** sa valeur au lieu d'appeler `res.json()` : Nest l'écrit en JSON, avec le statut `200`, ou `201` pour un `@Post()`. Pour un autre statut, le décorateur `@HttpCode(204)` se pose sur la méthode.

## Le service et l'injection de dépendances

Le contrôleur ne fait pas le travail : il le délègue à un **service**, une classe décorée par `@Injectable()`, déclarée dans `providers` du module. Le contrôleur ne crée pas ce service avec `new` : il le **demande** dans son constructeur, et Nest le lui fournit.

```scene
lesson: assets/nest.scene.json
step: injection
```

C'est l'**injection de dépendances** : au démarrage, l'**injecteur** de Nest lit le type du paramètre (`LoansService`), crée une seule instance du service, et la passe à tous ceux qui la demandent. Deux gains : le contrôleur ne sait pas comment le service se construit (avec quelle base, quelle configuration), et un test peut lui donner un faux service.

## Les pipes valident avant, les exceptions répondent après

Entre la requête et votre méthode, Nest fait passer chaque paramètre dans des **pipes** : `ParseIntPipe` convertit `"3"` en `3` ou répond `400` ; le `ValidationPipe`, activé pour toute l'application dans `main.ts`, contrôle le corps à partir des décorateurs du DTO. Dans l'autre sens, une **exception HTTP** lancée n'importe où (`throw new NotFoundException()`) devient la réponse correspondante.

```scene
lesson: assets/nest.scene.json
step: pipes
```

Voici le DTO que lit le `ValidationPipe`, écrit avec la bibliothèque class-validator, que la documentation de Nest présente en premier :

```typescript
export class CreateLoanDto {
  @IsString()
  @IsNotEmpty()
  title: string;

  @IsISO8601({ strict: true })
  dueDate: string;
}
```

Avec Express, ces trois rôles (convertir, valider, répondre une erreur) sont des middlewares que vous choisissez et écrivez ; avec Nest, ils ont une place et un nom, les mêmes dans tous les projets. Nest 12 accepte aussi un schéma zod à la place du DTO à décorateurs (`@Body({ schema })`) ; ce schéma est lu par un autre pipe, `StandardSchemaValidationPipe`, et non par le `ValidationPipe` présenté ici.

> ⚖️ **Ce que coûte la structure.** Nest demande TypeScript et une compilation, repose sur les décorateurs et `reflect-metadata`, et installe bien plus de dépendances qu'Express. Pour une petite API, un prototype ou un service de quelques routes, Express suffit souvent ; la structure de Nest paie quand l'équipe et le nombre de modules grandissent.

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "NestJS"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Dans un projet Nest, où écrivez-vous la lecture des emprunts dans le fichier de données ?"
    answers:
      - "Dans le contrôleur, méthode findAll"
      - "Dans le service LoansService, que le contrôleur appelle"
      - "Dans main.ts"
    correct: 2
    explanation: "Le contrôleur reçoit la requête et délègue ; le service porte le métier et l'accès aux données."
  - prompt: "Le contrôleur écrit `constructor(private readonly loansService: LoansService) {}`. Qui crée le LoansService ?"
    answers:
      - "Le contrôleur, au premier appel"
      - "L'injecteur de Nest, au démarrage, parce que LoansService est déclaré dans les providers du module"
      - "Personne : il faut écrire new LoansService()"
    correct: 2
    explanation: "C'est l'injection de dépendances : le contrôleur demande, Nest fournit une instance unique."
  - prompt: "`GET /loans/abc` répond 400 sans que la méthode findOne ait été appelée. Pourquoi ?"
    answers:
      - "Parce que ParseIntPipe a refusé de convertir \"abc\" en nombre, avant l'appel"
      - "Parce que le service a lancé une NotFoundException"
      - "Parce que Express ne connaît pas la route"
    correct: 1
    explanation: "Les pipes s'exécutent avant la méthode ; un paramètre invalide n'y arrive jamais."
```

## Récap

- Nest impose une **structure** : des **modules** (`@Module`), des **contrôleurs** (`@Controller`) pour HTTP, des **services** (`@Injectable`) pour le métier ; Express ou Fastify tournent dessous.
- Les routes s'écrivent en **décorateurs** (`@Get(':id')`, `@Param`, `@Body`) ; la méthode **renvoie** sa valeur, Nest l'écrit en JSON (200, ou 201 pour `@Post`).
- L'**injection de dépendances** : le contrôleur demande le service dans son constructeur, l'injecteur en crée une seule instance et la lui passe.
- Les **pipes** convertissent et valident avant l'appel (`ParseIntPipe`, `ValidationPipe` avec un **DTO**) ; une **exception HTTP** lancée devient la réponse (`NotFoundException`, 404).

📖 [Les contrôleurs (Nest)](https://docs.nestjs.com/controllers#routing) · [Les fournisseurs et l'injection de dépendances (Nest)](https://docs.nestjs.com/providers#dependency-injection) · [Les modules (Nest)](https://docs.nestjs.com/modules#feature-modules) · [Les pipes (Nest)](https://docs.nestjs.com/pipes#built-in-pipes)

Pour refaire avec Nest l'API d'emprunts écrite avec Express, et comparer : [La même API avec NestJS](https://byte-layers.com/fr/labs/nestjs-api-lab).

```ack
J'ai compris
```
