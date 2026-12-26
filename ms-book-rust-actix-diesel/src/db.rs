use diesel::MysqlConnection;
use diesel::r2d2::{ConnectionManager, Pool};
use std::env;

pub type DbPool = Pool<ConnectionManager<MysqlConnection>>;

const POOL_SIZE: u32 = 32;

pub fn create_pool() -> DbPool {
    let url = env::var("DATABASE_URL")
        .unwrap_or_else(|_| "mysql://root:root@book-mysql-db:3306/performance-books".into());
    Pool::builder()
        .max_size(POOL_SIZE)
        .test_on_check_out(false) // a ping per request doubles the round trips to MySQL
        .build(ConnectionManager::new(url))
        .expect("Failed to create db pool")
}
