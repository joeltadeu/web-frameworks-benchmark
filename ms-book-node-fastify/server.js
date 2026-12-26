import cluster from 'node:cluster';
import { availableParallelism } from 'node:os';
import Fastify from 'fastify';
import { bookController } from './src/book.controller.js';
import { BookRepository } from './src/book.repository.js';
import { BookService } from './src/book.service.js';

const POOL_SIZE = 32;
const WORKERS = availableParallelism();

// Node runs JavaScript on one thread, so one process per CPU shares the port and splits the pool
if (cluster.isPrimary) {
  for (let i = 0; i < WORKERS; i++) cluster.fork();
  cluster.on('exit', (worker, code) => {
    console.error(`worker ${worker.process.pid} exited with ${code}`);
    process.exit(1);
  });
} else {
  const repository = new BookRepository(Math.max(1, Math.floor(POOL_SIZE / WORKERS)));
  const app = Fastify();
  app.register(bookController(new BookService(repository)));
  await app.listen({ host: '0.0.0.0', port: 8080 });
}
