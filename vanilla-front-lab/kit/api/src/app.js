import { setTimeout as sleep } from 'node:timers/promises';
import express from 'express';
import cors from 'cors';
import { loansRouter } from './loans-router.js';

export const app = express();

// CORS : autorise seulement l'origine écrite dans CORS_ORIGIN (fichier .env).
if (process.env.CORS_ORIGIN) {
  app.use(cors({ origin: process.env.CORS_ORIGIN }));
}

// Retard artificiel, pour voir l'état « chargement » du front (API_DELAY_MS).
app.use(async (req, res, next) => {
  await sleep(Number(process.env.API_DELAY_MS ?? 0));
  next();
});

app.use((req, res, next) => {
  console.log(`${req.method} ${req.originalUrl}`);
  next();
});

app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ status: 'ok' });
});

app.use('/loans', loansRouter);

app.use((req, res) => {
  res.status(404).json({ error: 'Route inconnue' });
});

app.use((err, req, res, _next) => {
  const status = err.status ?? 500;
  if (status >= 500) console.error(err);
  res.status(status).json({ error: status >= 500 ? 'Erreur interne' : err.message });
});
