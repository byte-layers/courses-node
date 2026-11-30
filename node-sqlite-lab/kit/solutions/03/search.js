import { bookRepository } from "./book-repository.js";

const text = process.argv[2] ?? "";
const books = bookRepository.searchByTitle(text);
for (const book of books) console.log(`${book.id}. ${book.title}, ${book.author}`);
console.log(`${books.length} livre(s) trouvé(s)`);
