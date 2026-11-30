// Trois parties dans un seul fichier, pour l'exercice
import events from "node:events";

// reader : lit des emprunts, annonce chacun sur le bus, puis signale une ligne illisible
function startReader(bus) {
  for (const title of ["Dune", "Fondation"]) {
    bus._____("loan", { title });
  }
  bus.emit("error", new Error("ligne 3 illisible"));
}

// logger : écrit chaque emprunt annoncé, et les erreurs
function startLogger(bus) {
  bus._____("loan", (loan) => console.log("journal :", loan.title));
  bus.on("_____", (error) => console.error("erreur :", error.message));
}

// main : crée le bus et branche les deux parties
const bus = new events._____();
start_____(bus);
startReader(bus);
