import express from 'express';
import { load, save } from './store.js';

export const app = express();

app.use(express.json());

app.get('/tools', async (req, res) => {
  res.json(await load());
});

app.get('/tools/:id', async (req, res) => {
  const item = (await load()).find((i) => i.id === Number(req.params.id));
  if (!item) return res.status(404).json({ error: 'Matériel introuvable' });
  res.json(item);
});

app.post('/tools', async (req, res) => {
  const items = await load();
  const data = req.body ?? {};
  const id = items.reduce((max, i) => Math.max(max, i.id), 0) + 1;
  const tool = { id, name: data.name, owner: data.owner, available: data.available ?? true };
  items.push(tool);
  await save(items);
  res.status(201).location(`/tools/${id}`).json(tool);
});

app.put('/tools/:id', async (req, res) => {
  const items = await load();
  const id = Number(req.params.id);
  const index = items.findIndex((i) => i.id === id);
  if (index === -1) return res.status(404).json({ error: 'Matériel introuvable' });
  const data = req.body ?? {};
  const tool = { id, name: data.name, owner: data.owner, available: data.available };
  items[index] = tool;
  await save(items);
  res.json(tool);
});

app.delete('/tools/:id', async (req, res) => {
  const items = await load();
  const kept = items.filter((i) => i.id !== Number(req.params.id));
  if (kept.length === items.length) return res.status(404).json({ error: 'Matériel introuvable' });
  await save(kept);
  res.status(204).end();
});

app.use((req, res) => {
  res.status(404).json({ error: 'Route inconnue' });
});
