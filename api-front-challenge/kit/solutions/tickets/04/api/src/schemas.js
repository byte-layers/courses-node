import { z } from 'zod';

export const createSchema = z.object({
  title: z.string({ error: 'le titre est obligatoire' }).trim().min(1, 'le titre est obligatoire'),
  priority: z.enum(['low', 'normal', 'high'], { error: 'la priorité doit valoir low, normal ou high' }),
});

export const updateSchema = createSchema.extend({
  status: z.enum(['open', 'closed'], { error: 'le statut doit valoir open ou closed' }),
});

export function validate(schema) {
  return (req, res, next) => {
    const result = schema.safeParse(req.body);
    if (!result.success) {
      const issues = result.error.issues.map((issue) => ({ field: issue.path.join('.'), message: issue.message }));
      return res.status(400).json({ error: 'Données invalides', issues });
    }
    req.body = result.data;
    next();
  };
}
