import dataSource from './data-source.js'

await dataSource.initialize()

try {
  await dataSource.transaction(async (manager) => {
    await manager.query('LOCK TABLE main_tickets IN SHARE ROW EXCLUSIVE MODE')
    await manager.query(`
      WITH demo_tickets (title, description, created_by_ref) AS (
        VALUES
          ('Строительство офиса', 'Согласование проекта строительства офиса.', 1),
          ('Закупка ноутбуков', 'Согласование закупки ноутбуков для сотрудников.', 2),
          ('Продление лицензий ПО', NULL, 1)
      ), inserted_tickets AS (
        INSERT INTO tickets (title, description, created_by_ref)
        SELECT title, description, created_by_ref
        FROM demo_tickets
        WHERE NOT EXISTS (SELECT 1 FROM main_tickets)
        RETURNING id
      )
      INSERT INTO main_tickets (ticket_id)
      SELECT id FROM inserted_tickets
    `)
  })
} finally {
  await dataSource.destroy()
}
