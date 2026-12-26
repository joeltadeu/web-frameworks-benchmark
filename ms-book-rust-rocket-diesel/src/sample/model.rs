use chrono::NaiveDate;
use diesel::prelude::*;
use serde::Serialize;

use crate::schema::book;

#[derive(Queryable, Selectable, Serialize)]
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
