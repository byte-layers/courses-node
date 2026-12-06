// Projet en "type": "commonjs", ce qu'écrit npm init -y

// ── calc.js : partager la fonction ajouter avec les autres fichiers
function ajouter(a, b) {
  return a + b;
}
_____ = { ajouter };

// ── index.js : charger ajouter depuis calc.js, dans le même dossier
const { ajouter } = _____("./calc.js");

console.log(ajouter(2, 3));
