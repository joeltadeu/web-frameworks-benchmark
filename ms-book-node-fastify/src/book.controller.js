import { Readable } from 'node:stream';
import { bookSchema } from './book.model.js';

export function bookController(service) {
  return async (app) => {
    app.get('/v1/books/:id', {
      schema: {
        params: { type: 'object', properties: { id: { type: 'integer' } } },
        response: { 200: bookSchema },
      },
    }, async (request, reply) => {
      const book = await service.findById(request.params.id);
      return book ?? reply.code(404).send({ message: 'Book not found' });
    });

    app.get('/v1/books', {
      schema: {
        querystring: {
          type: 'object',
          properties: { after: { type: 'integer', default: 0 }, limit: { type: 'integer' } },
        },
        response: { 200: { type: 'array', items: bookSchema } },
      },
    }, async (request, reply) => {
      const { after, limit } = request.query;
      if (limit === undefined) {
        reply.type('application/json');
        return reply.send(Readable.from(jsonArray(service.findAll())));
      }
      return service.findPage(after, limit);
    });
  };
}

// Joins about 1000 books per chunk, because one network write per book is slow
async function* jsonArray(books) {
  let chunk = '[';
  let count = 0;
  for await (const book of books) {
    if (count > 0) chunk += ',';
    chunk += JSON.stringify(book);
    if (++count % 1000 === 0) {
      yield chunk;
      chunk = '';
    }
  }
  yield chunk + ']';
}
