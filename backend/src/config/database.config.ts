import type { DataSourceOptions } from 'typeorm'
import { existsSync } from 'node:fs'
import { env, loadEnvFile } from 'node:process'
import { CreateTickets1795737600000 } from '../database/migrations/1795737600000-create-tickets.js'
import { MainTicket } from '../modules/tickets/entities/main-ticket.entity.js'
import { Ticket } from '../modules/tickets/entities/ticket.entity.js'

export function getDatabaseOptions(): DataSourceOptions {
  const envFile = new URL('../../.env', import.meta.url)

  if (existsSync(envFile)) {
    loadEnvFile(envFile)
  }

  const url = env.APPROVAL_DATABASE_URL

  if (!url) {
    throw new Error('APPROVAL_DATABASE_URL is required')
  }

  return {
    type: 'postgres',
    url,
    entities: [Ticket, MainTicket],
    migrations: [CreateTickets1795737600000],
    synchronize: false,
    migrationsRun: false,
  }
}
