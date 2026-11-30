import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

const DB_PATH = join(import.meta.dirname, "library.db");

export function listBooks() {
  const db = new DatabaseSync(DB_PATH);
  const books = db.prepare("SELECT id, title, author FROM books ORDER BY title").all();
  db.close();
  return books;
}

export function findBook(id) {
  const db = new DatabaseSync(DB_PATH);
  const book = db.prepare("SELECT id, title, author FROM books WHERE id = ?").get(id);
  db.close();
  return book;
}

export function lendBook(bookId, borrower) {
  const db = new DatabaseSync(DB_PATH);
  const today = new Date().toISOString().slice(0, 10);
  const result = db
    .prepare("INSERT INTO loans (book_id, borrower, loaned_at) VALUES (?, ?, ?)")
    .run(bookId, borrower, today);
  db.close();
  return result.lastInsertRowid;
}
