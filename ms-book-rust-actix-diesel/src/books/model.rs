use crate::db::DbPool;
use crate::error_handler::CustomError;
use crate::schema::book;
use chrono::NaiveDate;
use diesel::prelude::*;
use serde::Serialize;

#[derive(Serialize, Queryable, Selectable)]
#[diesel(table_name = book)]
#[serde(rename_all = "camelCase")]
pub struct Book {
    pub id: i32,
    pub title: String,
    pub isbn: String,
    pub language_id: i32,
    pub num_pages: i32,
    pub publication_date: NaiveDate,
    pub publisher_id: i32,
}

impl Book {
    pub fn find_all(pool: &DbPool) -> Result<Vec<Self>, CustomError> {
        Ok(book::table.select(Book::as_select()).load(&mut pool.get()?)?)
    }

    pub fn find_page(pool: &DbPool, after: i32, limit: i64) -> Result<Vec<Self>, CustomError> {
        Ok(book::table
            .filter(book::id.gt(after))
            .order(book::id)
            .limit(limit)
            .select(Book::as_select())
            .load(&mut pool.get()?)?)
    }

    pub fn find(pool: &DbPool, id: i32) -> Result<Self, CustomError> {
        Ok(book::table
            .find(id)
            .select(Book::as_select())
            .first(&mut pool.get()?)?)
    }
}
