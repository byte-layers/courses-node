import { after, before, test } from 'node:test';
import assert from 'node:assert/strict';
import { once } from 'node:events';
import { mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

let server;
let base;

before(async () => {
  process.env.DATA_FILE = join(await mkdtemp(join(tmpdir(), 'tools-')), 'data.json');
  const { app } = await import('../src/app.js');
  server = app.listen(0);
  await once(server, 'listening');
  base = `http://localhost:${server.address().port}`;
});

after(() => server.close());

const post = (body) =>
  fetch(`${base}/tools`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });

test('POST /tools crée et répond 201', async () => {
  const res = await post({ name: 'Scie', owner: 'Léa' });
  assert.equal(res.status, 201);
  const created = await res.json();
  assert.equal(created.available, true);
});

test('POST /tools refuse un corps invalide', async () => {
  const res = await post({ name: '', owner: 'Léa' });
  assert.equal(res.status, 400);
});

test('GET /tools/999 répond 404', async () => {
  const res = await fetch(`${base}/tools/999`);
  assert.equal(res.status, 404);
});
