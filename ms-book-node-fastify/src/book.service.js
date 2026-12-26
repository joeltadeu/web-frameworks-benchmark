export class BookService {
  constructor(repository) {
    this.repository = repository;
  }

  findById(id) {
    return this.repository.findById(id);
  }

  findPage(after, limit) {
    return this.repository.findPage(after, Math.min(Math.max(Math.trunc(limit), 1), 1000));
  }

  findAll() {
    return this.repository.findAll();
  }
}
