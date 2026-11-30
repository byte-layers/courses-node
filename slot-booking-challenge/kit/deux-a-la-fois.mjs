// Envoie plusieurs réservations du même créneau dans le même instant, et compte les réponses
// Usage : node deux-a-la-fois.mjs [port] [créneau] [nombre]   (par défaut : 3046 10:00 2)
const [port = "3046", creneau = "10:00", nombre = "2"] = process.argv.slice(2);

const envoyer = (i) =>
  fetch(`http://localhost:${port}/reservations`, {
    method: "POST",
    redirect: "manual",
    body: new URLSearchParams({ creneau, nom: `Client${i}` }),
  }).then((reponse) => reponse.status);

const statuts = await Promise.all(Array.from({ length: Number(nombre) }, (_, i) => envoyer(i + 1)));
const acceptees = statuts.filter((s) => s === 302 || s === 303).length;
const refusees = statuts.filter((s) => s === 409).length;
console.log(`${statuts.length} réservations de ${creneau} : ${acceptees} acceptée(s), ${refusees} refusée(s) (409)`);
console.log(statuts.join(" "));
