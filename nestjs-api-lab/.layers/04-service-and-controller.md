---
title: "04 - Écrire le service et le contrôleur"
description: "Écrire le service des emprunts sur un fichier JSON, avec NotFoundException pour un emprunt inconnu ; puis adapter le contrôleur généré : PUT au lieu de PATCH, ParseIntPipe pour l'identifiant, 204 à la suppression ; tester le CRUD avec curl."
---

Le contrôleur reçoit les requêtes ; le **service** fait le travail. Avec Express, les routes appellent souvent un module **repository** écrit à la main ; ici, le service généré par la CLI tient ce rôle, et c'est une **classe** que Nest injecte dans le contrôleur. Les emprunts sont rangés dans un fichier `data/loans.json`, un tableau JSON.

## 04.1 - Le service des emprunts

<!-- goal: implement -->

D'abord, la forme d'un emprunt. Dans `src/loans/entities/loan.entity.ts`, la CLI a créé une classe vide `Loan`. Le bloc suivant la remplit :

```exec
cat > ~/byte-layers/node/loans-nest/src/loans/entities/loan.entity.ts <<'EOF'
export class Loan {
  id: number;
  title: string;
  borrower: string;
  dueDate: string;
  returned: boolean;
}
EOF
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cat > …/loan.entity.ts` | écrit ce que `cat` reçoit dans le fichier, en remplaçant son contenu |
> | `<<'EOF'` … `EOF` | donne à `cat` tout le texte jusqu'à la ligne `EOF` |

Le service garde les cinq méthodes générées, avec une différence de contrat : au lieu de rendre `undefined` ou `false` pour un emprunt qui n'existe pas, comme le ferait un repository simple, il **lève** une exception, `NotFoundException`. Nest l'attrape et répond `404`, avec le message donné : le contrôleur n'a pas à tester le résultat.

| Méthode | Rend | Si l'emprunt n'existe pas |
|---|---|---|
| `findAll()` | le tableau des emprunts | — |
| `findOne(id)` | l'emprunt | `throw new NotFoundException('Emprunt introuvable')` |
| `create(data)` | l'emprunt créé, avec l'`id` suivant (le plus grand plus un) | — |
| `update(id, data)` | l'emprunt remplacé | la même exception |
| `remove(id)` | rien | la même exception |

Le squelette donne la lecture et l'écriture du fichier (`load`, `save`), et `fields(data)`, qui recopie les quatre champs d'un DTO dans un objet simple : `returned` y vaut `false` s'il est absent.

🚧 **À écrire** : remplacez le contenu de `src/loans/loans.service.ts` par le squelette suivant, et complétez les `TODO`.

```typescript
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { Injectable, NotFoundException } from '@nestjs/common';
import { CreateLoanDto } from './dto/create-loan.dto.js';
import { Loan } from './entities/loan.entity.js';

@Injectable()
export class LoansService {
  private readonly file = process.env.LOANS_FILE ?? join(process.cwd(), 'data', 'loans.json');

  private async load(): Promise<Loan[]> {
    try {
      return JSON.parse(await readFile(this.file, 'utf8')) as Loan[];
    } catch (err) {
      if ((err as NodeJS.ErrnoException).code === 'ENOENT') return [];
      throw err;
    }
  }

  private async save(loans: Loan[]): Promise<void> {
    await mkdir(dirname(this.file), { recursive: true });
    await writeFile(this.file, JSON.stringify(loans, null, 2));
  }

  private fields(data: CreateLoanDto): Omit<Loan, 'id'> {
    const { title, borrower, dueDate, returned = false } = data;
    return { title, borrower, dueDate, returned };
  }

  async findAll(): Promise<Loan[]> {
    return this.load();
  }

  async findOne(id: number): Promise<Loan> {
    // TODO : chercher l'emprunt ; NotFoundException s'il n'existe pas
  }

  async create(data: CreateLoanDto): Promise<Loan> {
    // TODO : id suivant, { id, ...this.fields(data) }, push, save, le rendre
  }

  async update(id: number, data: CreateLoanDto): Promise<Loan> {
    // TODO : findIndex ; NotFoundException si -1 ; remplacer, save, le rendre
  }

  async remove(id: number): Promise<void> {
    // TODO : filter ; NotFoundException si rien n'a été retiré ; save
  }
}
```

`process.cwd()` est le dossier d'où l'on lance l'application : `npm run start:dev`, lancé à la racine du projet, range donc les emprunts dans `loans-nest/data/loans.json`.

📖 [Nest : les services (providers)](https://docs.nestjs.com/providers#services) · [Nest : les exceptions HTTP intégrées](https://docs.nestjs.com/exception-filters#built-in-http-exceptions)

```hint
`findOne` : `const loan = (await this.load()).find((l) => l.id === id); if (!loan) throw new NotFoundException('Emprunt introuvable'); return loan;`. Les trois autres relisent le tableau avec `this.load()`, cherchent l'emprunt (`findIndex` pour `update` et `remove`), lèvent la même exception s'il manque, et appellent `this.save(…)` après le changement. Pour `create`, l'`id` vaut le plus grand existant plus un : `loans.reduce((max, l) => Math.max(max, l.id), 0) + 1`.
```

Le serveur ne recompile pas encore : le contrôleur généré appelle `update` avec un `UpdateLoanDto`, que le service n'accepte plus. Son terminal affiche l'erreur de TypeScript ; la section suivante la corrige. En attendant, ce contrôle relit le service sans le lancer :

```verify
F=~/byte-layers/node/loans-nest/src/loans/loans.service.ts
[ -f "$F" ] || { echo "$F n'existe pas."; exit 1; }
grep -q 'TODO' "$F" && { echo "Il reste des TODO dans loans.service.ts."; exit 1; }
N=$(grep -c 'throw new NotFoundException' "$F")
[ "$N" -ge 3 ] || { echo "loans.service.ts lève NotFoundException $N fois : on l'attend dans findOne, update et remove."; exit 1; }
grep -q 'this.save' "$F" || { echo "Le service n'appelle jamais this.save : les emprunts ne seraient pas écrits."; exit 1; }
echo "Le service est complet ; il sera essayé pour de vrai après le contrôleur."
```

````solution
`src/loans/loans.service.ts` :

```typescript
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { Injectable, NotFoundException } from '@nestjs/common';
import { CreateLoanDto } from './dto/create-loan.dto.js';
import { Loan } from './entities/loan.entity.js';

@Injectable()
export class LoansService {
  private readonly file = process.env.LOANS_FILE ?? join(process.cwd(), 'data', 'loans.json');

  private async load(): Promise<Loan[]> {
    try {
      return JSON.parse(await readFile(this.file, 'utf8')) as Loan[];
    } catch (err) {
      if ((err as NodeJS.ErrnoException).code === 'ENOENT') return [];
      throw err;
    }
  }

  private async save(loans: Loan[]): Promise<void> {
    await mkdir(dirname(this.file), { recursive: true });
    await writeFile(this.file, JSON.stringify(loans, null, 2));
  }

  private fields(data: CreateLoanDto): Omit<Loan, 'id'> {
    const { title, borrower, dueDate, returned = false } = data;
    return { title, borrower, dueDate, returned };
  }

  async findAll(): Promise<Loan[]> {
    return this.load();
  }

  async findOne(id: number): Promise<Loan> {
    const loan = (await this.load()).find((l) => l.id === id);
    if (!loan) throw new NotFoundException('Emprunt introuvable');
    return loan;
  }

  async create(data: CreateLoanDto): Promise<Loan> {
    const loans = await this.load();
    const id = loans.reduce((max, l) => Math.max(max, l.id), 0) + 1;
    const loan: Loan = { id, ...this.fields(data) };
    loans.push(loan);
    await this.save(loans);
    return loan;
  }

  async update(id: number, data: CreateLoanDto): Promise<Loan> {
    const loans = await this.load();
    const index = loans.findIndex((l) => l.id === id);
    if (index === -1) throw new NotFoundException('Emprunt introuvable');
    loans[index] = { id, ...this.fields(data) };
    await this.save(loans);
    return loans[index];
  }

  async remove(id: number): Promise<void> {
    const loans = await this.load();
    const kept = loans.filter((l) => l.id !== id);
    if (kept.length === loans.length) throw new NotFoundException('Emprunt introuvable');
    await this.save(kept);
  }
}
```

Le fichier complet, écrit par une commande :

```bash
cd ~/byte-layers/node/loans-nest
mkdir -p src/loans
cat > src/loans/loans.service.ts <<'EOF'
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { Injectable, NotFoundException } from '@nestjs/common';
import { CreateLoanDto } from './dto/create-loan.dto.js';
import { Loan } from './entities/loan.entity.js';

@Injectable()
export class LoansService {
  private readonly file = process.env.LOANS_FILE ?? join(process.cwd(), 'data', 'loans.json');

  private async load(): Promise<Loan[]> {
    try {
      return JSON.parse(await readFile(this.file, 'utf8')) as Loan[];
    } catch (err) {
      if ((err as NodeJS.ErrnoException).code === 'ENOENT') return [];
      throw err;
    }
  }

  private async save(loans: Loan[]): Promise<void> {
    await mkdir(dirname(this.file), { recursive: true });
    await writeFile(this.file, JSON.stringify(loans, null, 2));
  }

  private fields(data: CreateLoanDto): Omit<Loan, 'id'> {
    const { title, borrower, dueDate, returned = false } = data;
    return { title, borrower, dueDate, returned };
  }

  async findAll(): Promise<Loan[]> {
    return this.load();
  }

  async findOne(id: number): Promise<Loan> {
    const loan = (await this.load()).find((l) => l.id === id);
    if (!loan) throw new NotFoundException('Emprunt introuvable');
    return loan;
  }

  async create(data: CreateLoanDto): Promise<Loan> {
    const loans = await this.load();
    const id = loans.reduce((max, l) => Math.max(max, l.id), 0) + 1;
    const loan: Loan = { id, ...this.fields(data) };
    loans.push(loan);
    await this.save(loans);
    return loan;
  }

  async update(id: number, data: CreateLoanDto): Promise<Loan> {
    const loans = await this.load();
    const index = loans.findIndex((l) => l.id === id);
    if (index === -1) throw new NotFoundException('Emprunt introuvable');
    loans[index] = { id, ...this.fields(data) };
    await this.save(loans);
    return loans[index];
  }

  async remove(id: number): Promise<void> {
    const loans = await this.load();
    const kept = loans.filter((l) => l.id !== id);
    if (kept.length === loans.length) throw new NotFoundException('Emprunt introuvable');
    await this.save(kept);
  }
}
EOF
```
````

## 04.2 - Le contrôleur : PUT, ParseIntPipe et 204

<!-- goal: implement -->

Le contrôleur généré diffère de l'API voulue sur trois points :

| Généré | Voulu | Outil de Nest |
|---|---|---|
| `@Patch(':id')` avec `UpdateLoanDto`, des champs facultatifs | `@Put(':id')` avec `CreateLoanDto` : l'emprunt complet, un remplacement | le décorateur `@Put` |
| `@Param('id') id: string`, puis `+id` : `+'abc'` vaut `NaN` | un identifiant entier, sinon `400` | **`ParseIntPipe`**, un pipe de paramètre : `@Param('id', ParseIntPipe) id: number` |
| `DELETE` répond `200`, le statut par défaut | `204 No Content` | **`@HttpCode(204)`** sur la méthode |

🚧 **À écrire** : modifiez `src/loans/loans.controller.ts` pour les trois points, puis supprimez `src/loans/dto/update-loan.dto.ts`, qui ne sert plus. Une méthode de contrôleur peut rendre une promesse : Nest attend son résultat avant de répondre.

📖 [Nest : les pipes de paramètres, `ParseIntPipe`](https://docs.nestjs.com/pipes#binding-pipes) · [Nest : le statut de réponse, `@HttpCode`](https://docs.nestjs.com/controllers#status-code) · [Nest : paramètres de route](https://docs.nestjs.com/controllers#route-parameters)

```hint
Les imports de `@nestjs/common` deviennent `Body, Controller, Delete, Get, HttpCode, Param, ParseIntPipe, Post, Put`. `@HttpCode(204)` se pose sous `@Delete(':id')`, au-dessus de la méthode `remove`.
```

Le serveur recompile. Testez la vie d'un emprunt ; la création d'abord, `-i` pour voir le statut :

```bash
curl -i -X POST http://localhost:3051/loans -H "Content-Type: application/json" -d '{"title":"Dune","borrower":"Karim","dueDate":"2026-12-15"}'
```

`201 Created`, et l'emprunt avec `"returned":false`. Puis un identifiant qui n'est pas un nombre :

```bash
curl http://localhost:3051/loans/abc
```

`ParseIntPipe` refuse la requête avant le contrôleur : `{"message":"Validation failed (numeric string is expected)","error":"Bad Request","statusCode":400}`. Un `DELETE` sur l'emprunt créé répond `204`, puis un `GET` sur lui répond `404` et `Emprunt introuvable`.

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
[ -f src/loans/dto/update-loan.dto.ts ] && { echo "src/loans/dto/update-loan.dto.ts existe encore : supprimez-le."; exit 1; }
C=$(curl -s -o "$T/post.json" -w '%{http_code}' -X POST "$B/loans" -H "Content-Type: application/json" -d '{"title":"Contrôle","borrower":"verify","dueDate":"2026-12-31","admin":true}')
[ "$C" = "201" ] || { echo "POST /loans répond $C : on attend 201."; exit 1; }
node -e '
const l = JSON.parse(require("fs").readFileSync(process.argv[1], "utf8"));
if (typeof l.id !== "number") { console.log(`POST /loans ne rend pas l emprunt créé avec un id : ${JSON.stringify(l)}`); process.exit(1); }
if (l.returned !== false) { console.log("returned devrait valoir false par défaut."); process.exit(1); }
if ("admin" in l) { console.log("Le champ inconnu admin a été enregistré : whitelist: true, et this.fields(data) dans le service."); process.exit(1); }
' "$T/post.json" || exit 1
ID=$(node -p 'JSON.parse(require("fs").readFileSync(process.argv[1],"utf8")).id' "$T/post.json")
curl -s "$B/loans" | grep -q '"Contrôle"' || { echo "GET /loans ne contient pas l'emprunt créé."; exit 1; }
curl -s "$B/loans/$ID" | grep -q '"Contrôle"' || { echo "GET /loans/$ID ne rend pas l'emprunt : ParseIntPipe est-il posé sur id ?"; exit 1; }
P=$(curl -s -X PUT "$B/loans/$ID" -H "Content-Type: application/json" -d '{"title":"Contrôle","borrower":"verify","dueDate":"2026-12-31","returned":true}')
echo "$P" | grep -q '"returned":true' || { echo "PUT /loans/$ID répond $P : on attend l'emprunt remplacé. La route est-elle en @Put ?"; exit 1; }
C=$(curl -s -o /dev/null -w '%{http_code}' -X PUT "$B/loans/$ID" -H "Content-Type: application/json" -d '{"returned":true}')
[ "$C" = "400" ] || { echo "Un PUT incomplet répond $C : on attend 400. Le PUT reçoit-il un CreateLoanDto ?"; exit 1; }
C=$(curl -s -o /dev/null -w '%{http_code}' "$B/loans/abc")
[ "$C" = "400" ] || { echo "GET /loans/abc répond $C : on attend 400, avec ParseIntPipe."; exit 1; }
C=$(curl -s -o /dev/null -w '%{http_code}' -X DELETE "$B/loans/$ID")
[ "$C" = "204" ] || { echo "DELETE /loans/$ID répond $C : on attend 204, avec @HttpCode(204)."; exit 1; }
R=$(curl -s -w ' %{http_code}' "$B/loans/$ID")
echo "$R" | grep -q 'Emprunt introuvable.* 404$' || { echo "GET /loans/$ID après suppression répond « $R » : on attend 404 et Emprunt introuvable."; exit 1; }
echo "Les cinq routes répondent les bons codes : 201, 200, 204, 400 et 404."
```

````solution
`src/loans/loans.controller.ts` :

```typescript
import { Body, Controller, Delete, Get, HttpCode, Param, ParseIntPipe, Post, Put } from '@nestjs/common';
import { CreateLoanDto } from './dto/create-loan.dto.js';
import { LoansService } from './loans.service.js';

@Controller('loans')
export class LoansController {
  constructor(private readonly loansService: LoansService) {}

  @Post()
  create(@Body() createLoanDto: CreateLoanDto) {
    return this.loansService.create(createLoanDto);
  }

  @Get()
  findAll() {
    return this.loansService.findAll();
  }

  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number) {
    return this.loansService.findOne(id);
  }

  @Put(':id')
  update(@Param('id', ParseIntPipe) id: number, @Body() updateLoanDto: CreateLoanDto) {
    return this.loansService.update(id, updateLoanDto);
  }

  @Delete(':id')
  @HttpCode(204)
  remove(@Param('id', ParseIntPipe) id: number) {
    return this.loansService.remove(id);
  }
}
```

Puis, dans le terminal : `rm src/loans/dto/update-loan.dto.ts`.

Les fichiers complets, écrits par une commande :

```bash
cd ~/byte-layers/node/loans-nest
mkdir -p src/loans
cat > src/loans/loans.controller.ts <<'EOF'
import { Body, Controller, Delete, Get, HttpCode, Param, ParseIntPipe, Post, Put } from '@nestjs/common';
import { CreateLoanDto } from './dto/create-loan.dto.js';
import { LoansService } from './loans.service.js';

@Controller('loans')
export class LoansController {
  constructor(private readonly loansService: LoansService) {}

  @Post()
  create(@Body() createLoanDto: CreateLoanDto) {
    return this.loansService.create(createLoanDto);
  }

  @Get()
  findAll() {
    return this.loansService.findAll();
  }

  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number) {
    return this.loansService.findOne(id);
  }

  @Put(':id')
  update(@Param('id', ParseIntPipe) id: number, @Body() updateLoanDto: CreateLoanDto) {
    return this.loansService.update(id, updateLoanDto);
  }

  @Delete(':id')
  @HttpCode(204)
  remove(@Param('id', ParseIntPipe) id: number) {
    return this.loansService.remove(id);
  }
}
EOF
rm -f src/loans/dto/update-loan.dto.ts
```
````
