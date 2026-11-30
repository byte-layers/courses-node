import { mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { INestApplication, ValidationPipe } from '@nestjs/common';
import { Test } from '@nestjs/testing';
import request from 'supertest';
import { AppModule } from '../src/app.module.js';

describe('/loans (e2e)', () => {
  let app: INestApplication;

  beforeAll(async () => {
    process.env.LOANS_FILE = join(await mkdtemp(join(tmpdir(), 'loans-')), 'loans.json');
    const moduleRef = await Test.createTestingModule({ imports: [AppModule] }).compile();
    app = moduleRef.createNestApplication();
    app.useGlobalPipes(new ValidationPipe({ whitelist: true, stopAtFirstError: true }));
    await app.init();
  });

  afterAll(async () => {
    await app.close();
  });

  it('POST /loans crée un emprunt et répond 201', () => {
    return request(app.getHttpServer())
      .post('/loans')
      .send({ title: 'Dune', borrower: 'Karim', dueDate: '2026-12-15' })
      .expect(201)
      .expect((res) => expect(res.body.returned).toBe(false));
  });

  it('POST /loans refuse un emprunt sans titre', () => {
    return request(app.getHttpServer())
      .post('/loans')
      .send({ borrower: 'Karim', dueDate: '2026-12-15' })
      .expect(400);
  });

  it('GET /loans/999 répond 404', () => {
    return request(app.getHttpServer()).get('/loans/999').expect(404);
  });
});
