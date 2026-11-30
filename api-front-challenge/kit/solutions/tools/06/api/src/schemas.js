import { z } from 'zod';

export const createSchema = z.object({
  name: z.string({ error: 'le nom est obligatoire' }).trim().min(1, 'le nom est obligatoire'),
  owner: z.string({ error: 'le propriétaire est obligatoire' }).trim().min(1, 'le propriétaire est obligatoire'),
  available: z.boolean({ error: 'available doit valoir true ou false' }).default(true),
});

export const updateSchema = createSchema;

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
