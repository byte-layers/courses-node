import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

export const db = new DatabaseSync(join(import.meta.dirname, "library.db"));
console.log("db.js : connexion ouverte");
