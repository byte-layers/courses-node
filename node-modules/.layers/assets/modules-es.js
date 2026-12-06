// ── calc.js : partager la fonction ajouter avec les autres fichiers
export function ajouter(a, b) {
  return a + b;
}

// ── index.js : charger ajouter depuis calc.js, dans le même dossier
import { ajouter } from "./calc.js";

console.log(ajouter(2, 3));
