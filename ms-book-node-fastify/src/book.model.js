export const bookSchema = {
  type: 'object',
  properties: {
    id: { type: 'integer' },
    title: { type: 'string' },
    isbn: { type: 'string' },
    languageId: { type: 'integer' },
    numPages: { type: 'integer' },
    publicationDate: { type: 'string' },
    publisherId: { type: 'integer' },
  },
};
