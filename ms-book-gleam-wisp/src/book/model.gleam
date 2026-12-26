import gleam/int
import gleam/json.{type Json}
import gleam/time/calendar.{type Date}

pub type Book {
  Book(
    id: Int,
    title: String,
    isbn: String,
    language_id: Int,
    num_pages: Int,
    publication_date: Date,
    publisher_id: Int,
  )
}

pub fn to_json(book: Book) -> Json {
  json.object([
    #("id", json.int(book.id)),
    #("title", json.string(book.title)),
    #("isbn", json.string(book.isbn)),
    #("languageId", json.int(book.language_id)),
    #("numPages", json.int(book.num_pages)),
    #("publicationDate", json.string(iso_date(book.publication_date))),
    #("publisherId", json.int(book.publisher_id)),
  ])
}

fn iso_date(date: Date) -> String {
  int.to_string(date.year)
  <> "-"
  <> two_digits(calendar.month_to_int(date.month))
  <> "-"
  <> two_digits(date.day)
}

fn two_digits(number: Int) -> String {
  case number < 10 {
    True -> "0" <> int.to_string(number)
    False -> int.to_string(number)
  }
}
