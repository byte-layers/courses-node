export async function up(knex) {
  await knex.schema.createTable("books", (table) => {
    table.increments("id");
    table.string("title").notNullable();
    table.string("author").notNullable();
  });
  await knex.schema.createTable("loans", (table) => {
    table.increments("id");
    table.integer("book_id").notNullable().references("id").inTable("books");
    table.string("borrower").notNullable();
    table.string("loaned_at").notNullable();
  });
}

export async function down(knex) {
  await knex.schema.dropTable("loans");
  await knex.schema.dropTable("books");
}
