import { createHash } from "node:crypto";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

const MIGRATIONS_DIR = join(import.meta.dirname, "migrations");
const db = new DatabaseSync(join(import.meta.dirname, "library.db"));

// 1. La table qui note ce qui est appliqué, avec l'empreinte de chaque fichier
db.exec(`CREATE TABLE IF NOT EXISTS migrations (
  name TEXT PRIMARY KEY,
  checksum TEXT NOT NULL,
  applied_at TEXT NOT NULL
)`);

// 2. Les fichiers, dans l'ordre de leur numéro, avec leur contenu et leur empreinte
const files = readdirSync(MIGRATIONS_DIR).filter((f) => f.endsWith(".sql")).sort();
const migrations = files.map((name) => {
  const sql = readFileSync(join(MIGRATIONS_DIR, name), "utf8");
  return { name, sql, checksum: createHash("sha256").update(sql).digest("hex") };
});

// 3. Ce qui est déjà appliqué : le nom et l'empreinte notés
const applied = new Map(
  db.prepare("SELECT name, checksum FROM migrations").all().map((row) => [row.name, row.checksum]),
);

// 4. Une migration déjà appliquée ne doit pas avoir changé
for (const migration of migrations) {
  const noted = applied.get(migration.name);
  if (noted && noted !== migration.checksum) {
    console.error(`${migration.name} a été modifiée après avoir été appliquée.`);
    console.error("Remettez le fichier tel qu'il était, et écrivez la modification dans une nouvelle migration.");
    process.exit(1);
  }
}

// 5. Appliquer le reste, chacune dans une transaction
const record = db.prepare("INSERT INTO migrations (name, checksum, applied_at) VALUES (?, ?, ?)");
let count = 0;
for (const migration of migrations) {
  if (applied.has(migration.name)) continue;
  db.exec("BEGIN");
  try {
    db.exec(migration.sql);
    record.run(migration.name, migration.checksum, new Date().toISOString());
    db.exec("COMMIT");
  } catch (error) {
    db.exec("ROLLBACK");
    console.error(`Échec de ${migration.name} : ${error.message}`);
    process.exit(1);
  }
  console.log(`Appliquée : ${migration.name}`);
  count++;
}
console.log(count === 0 ? "Base à jour, rien à appliquer." : `${count} migration(s) appliquée(s).`);
