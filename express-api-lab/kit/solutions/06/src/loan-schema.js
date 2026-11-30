import { z } from 'zod';

export const loanSchema = z.object({
  title: z.string({ error: 'le titre est obligatoire' }).trim().min(1, 'le titre est obligatoire'),
  borrower: z.string({ error: "l'emprunteur est obligatoire" }).trim().min(1, "l'emprunteur est obligatoire"),
  dueDate: z.iso.date({ error: 'la date doit être au format AAAA-MM-JJ' }),
  returned: z.boolean({ error: 'returned doit valoir true ou false' }).default(false),
});

export function validate(schema) {
  return (req, res, next) => {
    const result = schema.safeParse(req.body);
    if (!result.success) {
      const issues = result.error.issues.map((issue) => ({
        field: issue.path.join('.'),
        message: issue.message,
      }));
      return res.status(400).json({ error: 'Données invalides', issues });
    }
    req.body = result.data;
    next();
  };
}
