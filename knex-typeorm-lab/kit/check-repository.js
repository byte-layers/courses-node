// Contrôle le contrat du repository d'un dossier : node check-repository.js sqlite
const folder = process.argv[2];
if (!folder) {
  console.error("Usage : node check-repository.js <dossier>, par exemple sqlite, knex ou typeorm");
  process.exit(2);
}
const { bookRepository: repo } = await import(`./${folder}/book-repository.js`);

let failures = 0;
function check(label, ok) {
  console.log(`${ok ? "ok  " : "ÉCHEC"} ${label}`);
  if (!ok) failures++;
}

const tag = `contrôle ${Date.now()}`;
try {
  const book = await repo.create({ title: `Le livre du ${tag}`, author: "Ada Lovelace" });
  check("create rend le livre créé, avec son id", Number.isInteger(book?.id) && book.title === `Le livre du ${tag}`);

  const found = await repo.findById(book.id);
  check("findById le retrouve", found?.title === book.title && found?.author === "Ada Lovelace");
  check("findById rend null pour un id inconnu", (await repo.findById(999999999)) === null);

  const all = await repo.findAll();
  const titles = all.map((b) => b.title);
  check("findAll le contient, triés par titre", titles.includes(book.title) && titles.join("\n") === [...titles].sort((a, b) => (a < b ? -1 : a > b ? 1 : 0)).join("\n"));

  const hits = await repo.searchByTitle(tag);
  check("searchByTitle le trouve par un morceau du titre", hits.length === 1 && hits[0].id === book.id);
  check("searchByTitle résiste à une injection", (await repo.searchByTitle("' OR 1=1 --")).length === 0);

  const loan = await repo.lend(book.id, "Grace Hopper");
  check("lend rend l'emprunt, avec son id", Number.isInteger(loan?.id) && loan.borrower === "Grace Hopper");

  const loans = await repo.listLoans();
  const mine = loans.find((l) => l.id === loan.id);
  check("listLoans donne le titre du livre emprunté", mine?.title === book.title && mine?.borrower === "Grace Hopper" && typeof mine?.loanedAt === "string");
} catch (error) {
  console.log(`ÉCHEC le repository lève une erreur : ${error.message}`);
  failures++;
} finally {
  await repo.close?.();
}
console.log(failures === 0 ? `Le repository ${folder} respecte le contrat.` : `${failures} contrôle(s) en échec.`);
process.exitCode = failures === 0 ? 0 : 1;
