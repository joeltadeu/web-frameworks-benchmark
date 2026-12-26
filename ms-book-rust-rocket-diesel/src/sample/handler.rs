use rocket::http::Status;
use rocket::serde::json::Json;
use rocket::{State, get};

use crate::connection::{DbPool, run};
use crate::sample::model::Book;
use crate::sample::repository;

#[get("/?<after>&<limit>")]
pub async fn find_books(after: Option<i32>, limit: Option<i64>, pool: &State<DbPool>) -> Result<Json<Vec<Book>>, Status> {
    run(pool, move |connection| match limit {
        Some(limit) => repository::find_page(after.unwrap_or(0), limit.clamp(1, 1000), connection),
        None => repository::show_books(connection),
    })
    .await
    .map(Json)
}

#[get("/<id>")]
pub async fn get_book(id: i32, pool: &State<DbPool>) -> Result<Json<Book>, Status> {
    run(pool, move |connection| repository::get_book(id, connection))
        .await
        .map(Json)
}
