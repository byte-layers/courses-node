import { after, before, test } from 'node:test';
import assert from 'node:assert/strict';
import { once } from 'node:events';
import { mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

let server;
let base;

before(async () => {
  process.env.DATA_FILE = join(await mkdtemp(join(tmpdir(), 'tickets-')), 'data.json');
  const { app } = await import('../src/app.js');
  server = app.listen(0);
  await once(server, 'listening');
  base = `http://localhost:${server.address().port}`;
});

after(() => server.close());

const post = (body) =>
  fetch(`${base}/tickets`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });

test('POST /tickets crée et répond 201', async () => {
  const res = await post({ title: 'Écran noir', priority: 'high' });
  assert.equal(res.status, 201);
  const created = await res.json();
  assert.equal(created.status, 'open');
});

test('POST /tickets refuse un corps invalide', async () => {
  const res = await post({ title: 'Écran noir', priority: 'urgent' });
  assert.equal(res.status, 400);
});

test('GET /tickets/999 répond 404', async () => {
  const res = await fetch(`${base}/tickets/999`);
  assert.equal(res.status, 404);
});
