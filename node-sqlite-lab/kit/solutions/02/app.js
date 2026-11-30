import { bookRepository } from "./book-repository.js";
import { loanRepository } from "./loan-repository.js";

console.log("Les livres :");
for (const book of bookRepository.findAll()) console.log(`  ${book.id}. ${book.title}, ${book.author}`);

const loanId = loanRepository.lend(2, "Grace Hopper");
console.log(`Emprunt n° ${loanId} enregistré`);

console.log("Les emprunts :");
for (const loan of loanRepository.listWithTitles()) {
  console.log(`  ${loan.loanedAt} : ${loan.title}, emprunté par ${loan.borrower}`);
}
