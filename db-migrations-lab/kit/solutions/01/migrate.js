import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

const MIGRATIONS_DIR = join(import.meta.dirname, "migrations");
const db = new DatabaseSync(join(import.meta.dirname, "library.db"));

// 1. La table qui note ce qui est appliqué
db.exec(`CREATE TABLE IF NOT EXISTS migrations (
  name TEXT PRIMARY KEY,
  applied_at TEXT NOT NULL
)`);

// 2. Les fichiers, dans l'ordre de leur numéro
const files = readdirSync(MIGRATIONS_DIR).filter((f) => f.endsWith(".sql")).sort();

// 3. Ce qui est déjà appliqué
const applied = new Set(db.prepare("SELECT name FROM migrations").all().map((row) => row.name));

// 4. Appliquer le reste, chacune dans une transaction
const record = db.prepare("INSERT INTO migrations (name, applied_at) VALUES (?, ?)");
let count = 0;
for (const name of files) {
  if (applied.has(name)) continue;
  const sql = readFileSync(join(MIGRATIONS_DIR, name), "utf8");
  db.exec("BEGIN");
  try {
    db.exec(sql);
    record.run(name, new Date().toISOString());
    db.exec("COMMIT");
  } catch (error) {
    db.exec("ROLLBACK");
    console.error(`Échec de ${name} : ${error.message}`);
    process.exit(1);
  }
  console.log(`Appliquée : ${name}`);
  count++;
}
console.log(count === 0 ? "Base à jour, rien à appliquer." : `${count} migration(s) appliquée(s).`);
