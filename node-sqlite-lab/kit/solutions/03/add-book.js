import { bookRepository } from "./book-repository.js";

const [title, author] = process.argv.slice(2);
const book = bookRepository.create({ title, author });
console.log(`Ajouté : ${book.title} (n° ${book.id})`);
