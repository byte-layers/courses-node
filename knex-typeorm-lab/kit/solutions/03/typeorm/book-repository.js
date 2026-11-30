import { Like } from "typeorm";
import dataSource from "./data-source.js";

await dataSource.initialize();
const books = dataSource.getRepository("Book");
const loans = dataSource.getRepository("Loan");
const BOOK_FIELDS = { id: true, title: true, author: true };

export const bookRepository = {
  async findAll() {
    return books.find({ select: BOOK_FIELDS, order: { title: "ASC" } });
  },
  async findById(id) {
    return books.findOne({ select: BOOK_FIELDS, where: { id } });
  },
  async searchByTitle(text) {
    return books.find({ select: BOOK_FIELDS, where: { title: Like(`%${text}%`) }, order: { title: "ASC" } });
  },
  async create({ title, author }) {
    const { id } = await books.save({ title, author });
    return this.findById(id);
  },
  async lend(bookId, borrower) {
    const loanedAt = new Date().toISOString().slice(0, 10);
    const { id } = await loans.save({ book: { id: bookId }, borrower, loanedAt });
    return { id, bookId, borrower, loanedAt };
  },
  async listLoans() {
    const rows = await loans.find({ relations: { book: true }, order: { id: "ASC" } });
    return rows.map((loan) => ({
      id: loan.id,
      borrower: loan.borrower,
      loanedAt: loan.loanedAt,
      title: loan.book.title,
    }));
  },
  async close() {
    await dataSource.destroy();
  },
};
