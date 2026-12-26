use crate::books::Book;
use crate::db::DbPool;
use crate::error_handler::CustomError;
use actix_web::{HttpResponse, get, web};
use serde::Deserialize;

#[derive(Deserialize)]
struct Page {
    #[serde(default)]
    after: i32,
    limit: Option<i64>,
}

// Diesel is synchronous, so every query runs on actix's blocking pool
#[get("/v1/books")]
async fn find_books(pool: web::Data<DbPool>, page: web::Query<Page>) -> Result<HttpResponse, CustomError> {
    let books = web::block(move || match page.limit {
        Some(limit) => Book::find_page(&pool, page.after, limit.clamp(1, 1000)),
        None => Book::find_all(&pool),
    })
    .await??;
    Ok(HttpResponse::Ok().json(books))
}

#[get("/v1/books/{id}")]
async fn find(pool: web::Data<DbPool>, id: web::Path<i32>) -> Result<HttpResponse, CustomError> {
    let book = web::block(move || Book::find(&pool, id.into_inner())).await??;
    Ok(HttpResponse::Ok().json(book))
}

pub fn init_routes(config: &mut web::ServiceConfig) {
    config.service(find_books);
    config.service(find);
}
