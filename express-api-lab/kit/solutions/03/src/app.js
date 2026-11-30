import express from 'express';
import { loansRouter } from './loans-router.js';

export const app = express();

app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ status: 'ok' });
});

app.use('/loans', loansRouter);

app.use((req, res) => {
  res.status(404).json({ error: 'Route inconnue' });
});
