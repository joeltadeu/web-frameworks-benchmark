use std::env;

use diesel::MysqlConnection;
use diesel::r2d2::{ConnectionManager, Pool};
use diesel::result::QueryResult;
use rocket::http::Status;
use rocket::tokio::task::spawn_blocking;

pub type DbPool = Pool<ConnectionManager<MysqlConnection>>;

const POOL_SIZE: u32 = 32;

pub fn init_pool() -> DbPool {
    let url = env::var("DATABASE_URL")
        .unwrap_or_else(|_| "mysql://root:root@book-mysql-db:3306/performance-books".into());
    Pool::builder()
        .max_size(POOL_SIZE)
        .test_on_check_out(false) // a ping per request doubles the round trips to MySQL
        .build(ConnectionManager::new(url))
        .expect("db pool")
}

/// Diesel is synchronous, so every query runs on the blocking pool.
pub async fn run<T: Send + 'static>(
    pool: &DbPool,
    query: impl FnOnce(&mut MysqlConnection) -> QueryResult<T> + Send + 'static,
) -> Result<T, Status> {
    let pool = pool.clone();
    spawn_blocking(move || {
        let mut connection = pool.get().map_err(|_| Status::ServiceUnavailable)?;
        query(&mut connection).map_err(|error| match error {
            diesel::result::Error::NotFound => Status::NotFound,
            _ => Status::InternalServerError,
        })
    })
    .await
    .map_err(|_| Status::InternalServerError)?
}
