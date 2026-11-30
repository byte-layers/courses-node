import { db } from "./db.js";

const selectAll = db.prepare("SELECT id, title, author FROM books ORDER BY title");
const selectById = db.prepare("SELECT id, title, author FROM books WHERE id = ?");
const insert = db.prepare("INSERT INTO books (title, author) VALUES (?, ?)");

export const bookRepository = {
  findAll() {
    return selectAll.all();
  },
  findById(id) {
    return selectById.get(id);
  },
  create({ title, author }) {
    const { lastInsertRowid } = insert.run(title, author);
    return this.findById(lastInsertRowid);
  },
};
