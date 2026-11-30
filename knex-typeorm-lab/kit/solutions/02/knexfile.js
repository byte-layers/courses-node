export default {
  client: "better-sqlite3",
  connection: { filename: "./knex.db" },
  useNullAsDefault: true,
  migrations: { directory: "./knex/migrations", extension: "mjs", loadExtensions: [".mjs"] },
  seeds: { directory: "./knex/seeds", extension: "mjs", loadExtensions: [".mjs"] },
};
