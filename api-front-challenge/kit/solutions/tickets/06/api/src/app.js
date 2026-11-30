import express from 'express';
import cors from 'cors';
import { load, save } from './store.js';
import { createSchema, updateSchema, validate } from './schemas.js';

export const app = express();

app.use(cors({ origin: 'http://localhost:3055' }));
app.use(express.json());

app.get('/tickets', async (req, res) => {
  res.json(await load());
});

app.get('/tickets/:id', async (req, res) => {
  const item = (await load()).find((i) => i.id === Number(req.params.id));
  if (!item) return res.status(404).json({ error: 'Ticket introuvable' });
  res.json(item);
});

app.post('/tickets', validate(createSchema), async (req, res) => {
  const items = await load();
  const data = req.body ?? {};
  const id = items.reduce((max, i) => Math.max(max, i.id), 0) + 1;
  const ticket = { id, title: data.title, priority: data.priority, status: 'open' };
  items.push(ticket);
  await save(items);
  res.status(201).location(`/tickets/${id}`).json(ticket);
});

app.put('/tickets/:id', validate(updateSchema), async (req, res) => {
  const items = await load();
  const id = Number(req.params.id);
  const index = items.findIndex((i) => i.id === id);
  if (index === -1) return res.status(404).json({ error: 'Ticket introuvable' });
  const data = req.body ?? {};
  const ticket = { id, title: data.title, priority: data.priority, status: data.status };
  items[index] = ticket;
  await save(items);
  res.json(ticket);
});

app.delete('/tickets/:id', async (req, res) => {
  const items = await load();
  const kept = items.filter((i) => i.id !== Number(req.params.id));
  if (kept.length === items.length) return res.status(404).json({ error: 'Ticket introuvable' });
  await save(kept);
  res.status(204).end();
});

app.use((req, res) => {
  res.status(404).json({ error: 'Route inconnue' });
});

app.use((err, req, res, _next) => {
  const status = err.status ?? 500;
  if (status >= 500) console.error(err);
  res.status(status).json({ error: status >= 500 ? 'Erreur interne' : err.message });
});
