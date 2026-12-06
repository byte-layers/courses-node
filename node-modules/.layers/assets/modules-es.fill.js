// ── calc.js : partager la fonction ajouter avec les autres fichiers
_____ function ajouter(a, b) {
  return a + b;
}

// ── index.js : charger ajouter depuis calc.js, dans le même dossier
import { ajouter } from "_____";

console.log(ajouter(2, 3));
