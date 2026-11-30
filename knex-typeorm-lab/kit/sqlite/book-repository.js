import { readFileSync } from "node:fs";
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";

// Une connexion pour tout le module, et le schéma créé s'il manque
const db = new DatabaseSync(join(import.meta.dirname, "..", "sqlite.db"));
db.exec(readFileSync(join(import.meta.dirname, "schema.sql"), "utf8"));

const BOOK = "SELECT id, title, author FROM books";
const statements = {
  findAll: db.prepare(`${BOOK} ORDER BY title`),
  findById: db.prepare(`${BOOK} WHERE id = ?`),
  searchByTitle: db.prepare(`${BOOK} WHERE title LIKE '%' || ? || '%' ORDER BY title`),
  insertBook: db.prepare("INSERT INTO books (title, author) VALUES (?, ?)"),
  insertLoan: db.prepare("INSERT INTO loans (book_id, borrower, loaned_at) VALUES (?, ?, ?)"),
  listLoans: db.prepare(`
    SELECT loans.id, loans.borrower, loans.loaned_at AS loanedAt, books.title
    FROM loans JOIN books ON books.id = loans.book_id
    ORDER BY loans.id`),
};

export const bookRepository = {
  async findAll() {
    return statements.findAll.all();
  },
  async findById(id) {
    return statements.findById.get(id) ?? null;
  },
  async searchByTitle(text) {
    return statements.searchByTitle.all(text);
  },
  async create({ title, author }) {
    const { lastInsertRowid } = statements.insertBook.run(title, author);
    return this.findById(Number(lastInsertRowid));
  },
  async lend(bookId, borrower) {
    const loanedAt = new Date().toISOString().slice(0, 10);
    const { lastInsertRowid } = statements.insertLoan.run(bookId, borrower, loanedAt);
    return { id: Number(lastInsertRowid), bookId, borrower, loanedAt };
  },
  async listLoans() {
    return statements.listLoans.all();
  },
  async close() {
    db.close();
  },
};
