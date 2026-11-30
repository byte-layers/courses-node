import { EntitySchema } from "typeorm";

export const Book = new EntitySchema({
  name: "Book",
  tableName: "books",
  columns: {
    id: { type: Number, primary: true, generated: true },
    title: { type: String },
    author: { type: String },
  },
  relations: {
    loans: { type: "one-to-many", target: "Loan", inverseSide: "book" },
  },
});

export const Loan = new EntitySchema({
  name: "Loan",
  tableName: "loans",
  columns: {
    id: { type: Number, primary: true, generated: true },
    borrower: { type: String },
    loanedAt: { type: String, name: "loaned_at" },
  },
  relations: {
    book: {
      type: "many-to-one",
      target: "Book",
      joinColumn: { name: "book_id" },
      nullable: false,
      inverseSide: "loans",
    },
  },
});
