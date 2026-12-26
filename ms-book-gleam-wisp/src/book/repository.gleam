import bath
import book/model.{type Book, Book}
import gleam/dynamic/decode
import gleam/erlang/process.{type Subject}
import gleam/time/calendar
import shork

pub type Pool =
  Subject(bath.Msg(shork.Connection))

const pool_size = 32

const timeout = 60_000

const columns = "SELECT id, title, isbn, language_id, num_pages, publication_date, publisher_id FROM book"

// shork opens single connections, so bath keeps the pool
pub fn start_pool() {
  bath.new(fn() {
    shork.default_config()
    |> shork.host("book-mysql-db")
    |> shork.user("root")
    |> shork.password("root")
    |> shork.database("performance-books")
    // keeps the prepared statements between requests
    |> shork.query_cache_time(3_600_000)
    |> shork.connect
    |> Ok
  })
  |> bath.size(pool_size)
  |> bath.creation_strategy(bath.Eager)
  |> bath.on_shutdown(shork.disconnect)
  |> bath.start(timeout)
}

pub fn find_by_id(pool: Pool, id: Int) -> List(Book) {
  shork.query(columns <> " WHERE id = ?")
  |> shork.parameter(shork.int(id))
  |> run(pool)
}

pub fn find_page(pool: Pool, after: Int, limit: Int) -> List(Book) {
  shork.query(columns <> " WHERE id > ? ORDER BY id LIMIT ?")
  |> shork.parameter(shork.int(after))
  |> shork.parameter(shork.int(limit))
  |> run(pool)
}

fn run(query: shork.Query(a), pool: Pool) -> List(Book) {
  let query = shork.returning(query, book_decoder())
  let assert Ok(Ok(result)) =
    bath.apply_blocking(pool, timeout, fn(connection) {
      bath.keep() |> bath.returning(shork.execute(query, connection))
    })
  result.rows
}

fn book_decoder() -> decode.Decoder(Book) {
  use id <- decode.field(0, decode.int)
  use title <- decode.field(1, decode.string)
  use isbn <- decode.field(2, decode.string)
  use language_id <- decode.field(3, decode.int)
  use num_pages <- decode.field(4, decode.int)
  use publication_date <- decode.field(5, date_decoder())
  use publisher_id <- decode.field(6, decode.int)
  decode.success(Book(
    id:,
    title:,
    isbn:,
    language_id:,
    num_pages:,
    publication_date:,
    publisher_id:,
  ))
}

fn date_decoder() -> decode.Decoder(calendar.Date) {
  use year <- decode.field(0, decode.int)
  use month <- decode.field(1, decode.int)
  use day <- decode.field(2, decode.int)
  case calendar.month_from_int(month) {
    Ok(month) -> decode.success(calendar.Date(year:, month:, day:))
    Error(_) ->
      decode.failure(calendar.Date(1970, calendar.January, 1), "Date")
  }
}
