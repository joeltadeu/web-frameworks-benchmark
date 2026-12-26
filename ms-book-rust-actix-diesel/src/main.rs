use actix_web::{App, HttpServer, web};
use std::env;

mod books;
mod db;
mod error_handler;
mod schema;

#[actix_web::main]
async fn main() -> std::io::Result<()> {
    let pool = web::Data::new(db::create_pool());
    let host = env::var("HOST").unwrap_or_else(|_| "0.0.0.0".into());
    let port = env::var("PORT").unwrap_or_else(|_| "8080".into());

    HttpServer::new(move || {
        App::new()
            .app_data(pool.clone())
            .configure(books::init_routes)
    })
    .bind(format!("{host}:{port}"))?
    .run()
    .await
}
