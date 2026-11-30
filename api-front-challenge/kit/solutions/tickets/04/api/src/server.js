import { app } from './app.js';

const port = Number(process.env.PORT ?? 3054);

app.listen(port, () => {
  console.log(`API Tickets de support sur http://localhost:${port}`);
});
