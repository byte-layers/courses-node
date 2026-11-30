import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';

function dataFile() {
  return process.env.LOANS_FILE ?? join(import.meta.dirname, '..', 'data', 'loans.json');
}

async function load() {
  try {
    return JSON.parse(await readFile(dataFile(), 'utf8'));
  } catch (err) {
    if (err.code === 'ENOENT') return [];
    throw err;
  }
}

async function save(loans) {
  await mkdir(dirname(dataFile()), { recursive: true });
  await writeFile(dataFile(), JSON.stringify(loans, null, 2));
}

export async function findAll() {
  return load();
}

export async function findById(id) {
  const loans = await load();
  return loans.find((loan) => loan.id === id);
}

export async function create(data) {
  const loans = await load();
  const id = loans.reduce((max, loan) => Math.max(max, loan.id), 0) + 1;
  const loan = { id, ...data };
  loans.push(loan);
  await save(loans);
  return loan;
}

export async function update(id, data) {
  const loans = await load();
  const index = loans.findIndex((loan) => loan.id === id);
  if (index === -1) return undefined;
  loans[index] = { id, ...data };
  await save(loans);
  return loans[index];
}

export async function remove(id) {
  const loans = await load();
  const kept = loans.filter((loan) => loan.id !== id);
  if (kept.length === loans.length) return false;
  await save(kept);
  return true;
}
