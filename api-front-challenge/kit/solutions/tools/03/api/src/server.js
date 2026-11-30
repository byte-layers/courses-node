import { app } from './app.js';

const port = Number(process.env.PORT ?? 3054);

app.listen(port, () => {
  console.log(`API Matériel prêté sur http://localhost:${port}`);
});
