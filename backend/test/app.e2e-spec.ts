import type { INestApplication } from '@nestjs/common'
import type { TestingModule } from '@nestjs/testing'
import type { HealthResponse } from '@project/contracts'
import type { App } from 'supertest/types.js'
import { Test } from '@nestjs/testing'
import request from 'supertest'
import { AppModule } from './../src/app.module.js'

describe('AppController (e2e)', () => {
  let app: INestApplication<App>

  beforeEach(async () => {
    const moduleFixture: TestingModule = await Test.createTestingModule({
      imports: [AppModule],
    }).compile()

    app = moduleFixture.createNestApplication()
    await app.init()
  })

  it('/ (GET)', () => {
    return request(app.getHttpServer())
      .get('/')
      .expect(200)
      .expect('Hello World!')
  })

  it('GET /api/health returns the shared health response', () => {
    const response = { status: 'ok' } satisfies HealthResponse

    return request(app.getHttpServer())
      .get('/api/health')
      .expect('Content-Type', /json/)
      .expect(200, response)
  })

  afterEach(async () => {
    await app.close()
  })
})
