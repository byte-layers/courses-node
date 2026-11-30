import { Router } from 'express';
import * as loans from './loans-repository.js';
import { loanSchema, validate } from './loan-schema.js';

export const loansRouter = Router();

loansRouter.get('/', async (req, res) => {
  res.json(await loans.findAll());
});

loansRouter.get('/:id', async (req, res) => {
  const loan = await loans.findById(Number(req.params.id));
  if (!loan) return res.status(404).json({ error: 'Emprunt introuvable' });
  res.json(loan);
});

loansRouter.post('/', validate(loanSchema), async (req, res) => {
  const loan = await loans.create(req.body);
  res.status(201).location(`/loans/${loan.id}`).json(loan);
});

loansRouter.put('/:id', validate(loanSchema), async (req, res) => {
  const loan = await loans.update(Number(req.params.id), req.body);
  if (!loan) return res.status(404).json({ error: 'Emprunt introuvable' });
  res.json(loan);
});

loansRouter.delete('/:id', async (req, res) => {
  const deleted = await loans.remove(Number(req.params.id));
  if (!deleted) return res.status(404).json({ error: 'Emprunt introuvable' });
  res.status(204).end();
});
