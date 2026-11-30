import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';

function dataFile() {
  return process.env.DATA_FILE ?? join(import.meta.dirname, '..', 'data', 'tickets.json');
}

export async function load() {
  try {
    return JSON.parse(await readFile(dataFile(), 'utf8'));
  } catch (err) {
    if (err.code === 'ENOENT') return [];
    throw err;
  }
}

export async function save(items) {
  await mkdir(dirname(dataFile()), { recursive: true });
  await writeFile(dataFile(), JSON.stringify(items, null, 2));
}
