mod controller;
mod model;
mod repository;
mod service;

use repository::BookRepository;
use service::BookService;

#[tokio::main]
async fn main() {
    let repository = BookRepository::connect().await.expect("cannot connect to MySQL");
    let app = controller::router(BookService::new(repository));
    let listener = tokio::net::TcpListener::bind("0.0.0.0:8080").await.expect("port 8080 is busy");
    axum::serve(listener, app).await.expect("server stopped");
}
