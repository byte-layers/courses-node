import { app } from './app.js';

const port = Number(process.env.PORT ?? 3050);

app.listen(port, () => {
  console.log(`API des emprunts sur http://localhost:${port}`);
});
