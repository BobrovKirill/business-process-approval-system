import { randomBytes } from 'node:crypto'
import { appendFileSync, existsSync, readFileSync } from 'node:fs'
import { parseEnv } from 'node:util'
import pg from 'pg'

const config = parseEnv(readFileSync(new URL('../../.env', import.meta.url), 'utf8'))
const envFile = new URL('../.env', import.meta.url)
const port = Number(config.POSTGRES_PORT ?? 55432)
const admin = new pg.Client({
  host: '127.0.0.1',
  port,
  database: 'postgres',
  user: 'postgres',
  password: config.POSTGRES_PASSWORD,
})

await admin.connect()

try {
  await admin.query('SELECT pg_advisory_lock(hashtext(\'approval_db local setup\'))')
  const roles = await admin.query('SELECT 1 FROM pg_roles WHERE rolname = \'approval_service\'')
  const existing = existsSync(envFile)
    ? readFileSync(envFile, 'utf8')
    : ''
  let url = parseEnv(existing).APPROVAL_DATABASE_URL

  if (!url) {
    if (roles.rowCount) {
      throw new Error('Восстановите APPROVAL_DATABASE_URL для существующей роли approval_service в backend/.env.')
    }

    const password = randomBytes(32).toString('hex')
    url = `postgresql://approval_service:${password}@127.0.0.1:${port}/approval_db`
    const separator = existing && !existing.endsWith('\n')
      ? '\n'
      : ''
    appendFileSync(envFile, `${separator}APPROVAL_DATABASE_URL=${url}\n`, { mode: 0o600 })
  }

  const target = new URL(url)

  if (!['postgres:', 'postgresql:'].includes(target.protocol)
    || !['localhost', '127.0.0.1'].includes(target.hostname)
    || Number(target.port || 5432) !== port || target.pathname !== '/approval_db'
    || target.username !== 'approval_service' || !target.password) {
    throw new Error('Проверьте адрес локальной approval_db и роль approval_service в backend/.env.')
  }

  if (!roles.rowCount) {
    const result = await admin.query(
      'SELECT format(\'CREATE ROLE approval_service LOGIN PASSWORD %L\', $1::text) AS ddl',
      [
        decodeURIComponent(target.password),
      ],
    )
    await admin.query(result.rows[0].ddl)
  }

  const databases = await admin.query(
    'SELECT pg_get_userbyid(datdba) AS owner FROM pg_database WHERE datname = \'approval_db\'',
  )

  if (!databases.rowCount) {
    await admin.query('CREATE DATABASE approval_db OWNER approval_service')
  } else if (databases.rows[0].owner !== 'approval_service') {
    throw new Error('У существующей approval_db другой владелец. Проверьте настройки локального стенда.')
  }

  await admin.query('REVOKE ALL ON DATABASE approval_db FROM PUBLIC')
  const client = new pg.Client({ connectionString: url })
  await client.connect()
  await client.end()
  console.log('Подключение к approval_db под ролью approval_service готово.')
} finally {
  await admin.end()
}
