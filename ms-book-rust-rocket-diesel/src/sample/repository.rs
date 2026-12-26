use diesel::prelude::*;

use crate::sample::model::Book;
use crate::schema::book;

pub fn show_books(connection: &mut MysqlConnection) -> QueryResult<Vec<Book>> {
    book::table.select(Book::as_select()).load(connection)
}

pub fn find_page(after: i32, limit: i64, connection: &mut MysqlConnection) -> QueryResult<Vec<Book>> {
    book::table
        .filter(book::id.gt(after))
        .order(book::id)
        .limit(limit)
        .select(Book::as_select())
        .load(connection)
}

pub fn get_book(id: i32, connection: &mut MysqlConnection) -> QueryResult<Book> {
    book::table.find(id).select(Book::as_select()).first(connection)
}
