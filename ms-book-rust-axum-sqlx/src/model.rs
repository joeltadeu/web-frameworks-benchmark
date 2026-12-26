use chrono::NaiveDate;
use serde::Serialize;
use sqlx::FromRow;

#[derive(Serialize, FromRow)]
#[serde(rename_all = "camelCase")]
pub struct Book {
    id: i32,
    title: String,
    isbn: String,
    language_id: i32,
    num_pages: i32,
    publication_date: NaiveDate,
    publisher_id: i32,
}
