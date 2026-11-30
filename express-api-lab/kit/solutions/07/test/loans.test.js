import { after, before, test } from 'node:test';
import assert from 'node:assert/strict';
import { once } from 'node:events';
import { mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

let server;
let base;

before(async () => {
  const dir = await mkdtemp(join(tmpdir(), 'loans-'));
  process.env.LOANS_FILE = join(dir, 'loans.json');
  const { app } = await import('../src/app.js');
  server = app.listen(0);
  await once(server, 'listening');
  base = `http://localhost:${server.address().port}`;
});

after(() => server.close());

test('POST /loans crée un emprunt et répond 201', async () => {
  const res = await fetch(`${base}/loans`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title: 'Dune', borrower: 'Karim', dueDate: '2026-12-15' }),
  });
  assert.equal(res.status, 201);
  const loan = await res.json();
  assert.equal(loan.title, 'Dune');
  assert.equal(loan.returned, false);
});

test('POST /loans refuse un emprunt sans titre', async () => {
  const res = await fetch(`${base}/loans`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ borrower: 'Karim', dueDate: '2026-12-15' }),
  });
  assert.equal(res.status, 400);
});

test('GET /loans/999 répond 404', async () => {
  const res = await fetch(`${base}/loans/999`);
  assert.equal(res.status, 404);
});
