import dataSource from "./typeorm/data-source.js";

await dataSource.initialize();
const loans = dataSource.getRepository("Loan");
const books = dataSource.getRepository("Book");

if (process.argv[2] === "join") {
  // Une seule requête : les emprunts et leurs livres, par une jointure
  for (const loan of await loans.find({ relations: { book: true } })) {
    console.log(`${loan.borrower} : ${loan.book.title}`);
  }
} else {
  // Une requête pour les emprunts, puis une par emprunt pour son livre
  for (const loan of await loans.find({ loadRelationIds: true })) {
    const book = await books.findOneBy({ id: loan.book });
    console.log(`${loan.borrower} : ${book.title}`);
  }
}
await dataSource.destroy();
