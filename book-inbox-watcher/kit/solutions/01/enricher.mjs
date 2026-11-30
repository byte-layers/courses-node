// enricher.mjs : écoute « parsed », émet « enriched » (sans appel à l'API pour l'instant)
export function startEnricher(bus) {
  bus.on("parsed", ({ file, books }) => {
    const results = books.map(({ title, author }) => ({ title, author, found: false }));
    bus.emit("enriched", { file, books: results });
  });
}
