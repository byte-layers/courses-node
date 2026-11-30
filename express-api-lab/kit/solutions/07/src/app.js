import express from 'express';
import cors from 'cors';
import morgan from 'morgan';
import { loansRouter } from './loans-router.js';

export const app = express();

app.use(morgan('dev'));
app.use(cors({ origin: 'http://localhost:3053' }));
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
