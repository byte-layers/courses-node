import { DataSource } from "typeorm";
import { Book, Loan } from "./entities.js";

export default new DataSource({
  type: "better-sqlite3",
  database: "typeorm.db",
  entities: [Book, Loan],
  migrations: ["typeorm/migrations/*.js"],
  logging: process.env.SQL_LOG === "1" ? ["query"] : false,
});
