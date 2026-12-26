import mysql from 'mysql2';

const SELECT = `SELECT id, title, isbn, language_id AS languageId, num_pages AS numPages,
  publication_date AS publicationDate, publisher_id AS publisherId FROM book`;

export class BookRepository {
  constructor(connectionLimit) {
    this.pool = mysql.createPool({
      host: 'book-mysql-db',
      user: 'root',
      password: 'root',
      database: 'performance-books',
      connectionLimit,
      dateStrings: true,
    });
    this.db = this.pool.promise();
  }

  async findById(id) {
    const [rows] = await this.db.execute(`${SELECT} WHERE id = ?`, [id]);
    return rows[0];
  }

  // mysql2 sends numbers as doubles, which MySQL rejects in LIMIT; the service already made it a safe integer
  async findPage(after, limit) {
    const [rows] = await this.db.execute(`${SELECT} WHERE id > ? ORDER BY id LIMIT ${limit}`, [after]);
    return rows;
  }

  // Row by row, so the table is never held in memory
  findAll() {
    return this.pool.query(SELECT).stream({ highWaterMark: 1000 });
  }
}
