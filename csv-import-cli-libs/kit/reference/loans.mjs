// loans.mjs : ce qui ne dépend pas de la lecture du CSV, partagé par les deux versions

// Les noms de colonnes de chaque bibliothèque, vers ceux du JSON
export const COLUMNS = {
  "titre": "title",
  "auteur": "author",
  "date_emprunt": "loanedOn",
  "date": "loanedOn",
  "emprunte_le": "loanedOn",
  "carte": "card",
  "n° carte": "card",
};

// 2026-11-03, 2026-11-01T10:24:00 ou 8/11/2026 : rend 2026-11-08, ou null
export function normalizeDate(value) {
  let match = value.match(/^(\d{4})-(\d{2})-(\d{2})/);
  let year, month, day;
  if (match) {
    [, year, month, day] = match.map(Number);
  } else {
    match = value.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
    if (!match) return null;
    [, day, month, year] = match.map(Number);
  }
  const date = new Date(Date.UTC(year, month - 1, day));
  if (date.getUTCMonth() !== month - 1 || date.getUTCDate() !== day) return null;
  return date.toISOString().slice(0, 10);
}

// Une ligne lue ({ library, line, title, author, loanedOn, card }) : l'emprunt, ou un message
export function toLoan(row) {
  const loanedOn = normalizeDate(row.loanedOn ?? "");
  if (!loanedOn) return { error: `${row.library}.csv:${row.line} : date « ${row.loanedOn} » illisible` };
  const { library, card, title, author } = row;
  return { loan: { library, card, title, author, loanedOn } };
}

export function dedupe(loans) {
  const seen = new Set();
  return loans.filter((loan) => {
    const key = `${loan.card}|${loan.title.toLowerCase()}|${loan.loanedOn}`;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

export function sortLoans(loans, field) {
  const key = field === "title" ? "title" : "loanedOn";
  return loans.sort((a, b) => a[key].localeCompare(b[key], "fr") || a.title.localeCompare(b.title, "fr"));
}
