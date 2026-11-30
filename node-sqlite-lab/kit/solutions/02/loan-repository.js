import { db } from "./db.js";

const insert = db.prepare("INSERT INTO loans (book_id, borrower, loaned_at) VALUES (?, ?, ?)");
const selectWithTitles = db.prepare(`
  SELECT loans.id, loans.borrower, loans.loaned_at AS loanedAt, books.title
  FROM loans JOIN books ON books.id = loans.book_id
  ORDER BY loans.id`);

export const loanRepository = {
  lend(bookId, borrower) {
    const today = new Date().toISOString().slice(0, 10);
    return insert.run(bookId, borrower, today).lastInsertRowid;
  },
  listWithTitles() {
    return selectWithTitles.all();
  },
};
