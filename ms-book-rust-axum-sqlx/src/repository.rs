use futures_util::{Stream, StreamExt};
use sqlx::Error;
use sqlx::mysql::{MySqlConnectOptions, MySqlPool, MySqlPoolOptions, MySqlSslMode};

use crate::model::Book;

const POOL_SIZE: u32 = 32;

#[derive(Clone)]
pub struct BookRepository {
    pool: MySqlPool,
}

impl BookRepository {
    pub async fn connect() -> Result<Self, Error> {
        let options = MySqlConnectOptions::new()
            .host("book-mysql-db")
            .username("root")
            .password("root")
            .database("performance-books")
            .ssl_mode(MySqlSslMode::Disabled);
        let pool = MySqlPoolOptions::new()
            .max_connections(POOL_SIZE)
            .min_connections(POOL_SIZE)
            .test_before_acquire(false) // a ping per request doubles the round trips to MySQL
            .connect_with(options)
            .await?;
        Ok(Self { pool })
    }

    pub async fn find_by_id(&self, id: i32) -> Result<Option<Book>, Error> {
        sqlx::query_as("SELECT id, title, isbn, language_id, num_pages, publication_date, publisher_id FROM book WHERE id = ?")
            .bind(id)
            .fetch_optional(&self.pool)
            .await
    }

    pub async fn find_page(&self, after: i32, limit: i64) -> Result<Vec<Book>, Error> {
        sqlx::query_as("SELECT id, title, isbn, language_id, num_pages, publication_date, publisher_id FROM book WHERE id > ? ORDER BY id LIMIT ?")
            .bind(after)
            .bind(limit)
            .fetch_all(&self.pool)
            .await
    }

    /// Up to 1000 books at a time, so the table is never held in memory.
    pub fn find_all(&self) -> impl Stream<Item = Vec<Result<Book, Error>>> + Send + '_ {
        sqlx::query_as("SELECT id, title, isbn, language_id, num_pages, publication_date, publisher_id FROM book")
            .fetch(&self.pool)
            .ready_chunks(1000)
    }
}
