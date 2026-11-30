import knexFactory from "knex";
import config from "../knexfile.js";

const knex = knexFactory(config);
const BOOK_COLUMNS = ["id", "title", "author"];

export const bookRepository = {
  async findAll() {
    return knex("books").select(BOOK_COLUMNS).orderBy("title");
  },
  async findById(id) {
    return (await knex("books").select(BOOK_COLUMNS).where({ id }).first()) ?? null;
  },
  async searchByTitle(text) {
    return knex("books").select(BOOK_COLUMNS).whereLike("title", `%${text}%`).orderBy("title");
  },
  async create({ title, author }) {
    const [{ id }] = await knex("books").insert({ title, author }).returning("id");
    return this.findById(id);
  },
  async lend(bookId, borrower) {
    const loanedAt = new Date().toISOString().slice(0, 10);
    const [{ id }] = await knex("loans")
      .insert({ book_id: bookId, borrower, loaned_at: loanedAt })
      .returning("id");
    return { id, bookId, borrower, loanedAt };
  },
  async listLoans() {
    return knex("loans")
      .join("books", "books.id", "loans.book_id")
      .select("loans.id", "loans.borrower", "loans.loaned_at as loanedAt", "books.title")
      .orderBy("loans.id");
  },
  async close() {
    await knex.destroy();
  },
};
