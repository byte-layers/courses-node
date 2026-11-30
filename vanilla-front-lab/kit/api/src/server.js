import { app } from './app.js';

const port = Number(process.env.PORT ?? 3052);

app.listen(port, () => {
  console.log(`API des emprunts sur http://localhost:${port}`);
  console.log(`CORS : ${process.env.CORS_ORIGIN ?? 'aucune origine autorisée'}`);
});
