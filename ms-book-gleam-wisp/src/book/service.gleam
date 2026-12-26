import book/model.{type Book}
import book/repository.{type Pool}
import gleam/int
import gleam/list

const block_size = 1000

pub fn find_by_id(pool: Pool, id: Int) -> Result(Book, Nil) {
  repository.find_by_id(pool, id) |> list.first
}

pub fn find_page(pool: Pool, after: Int, limit: Int) -> List(Book) {
  repository.find_page(pool, after, int.clamp(limit, 1, 1000))
}

/// shork cannot stream rows, so this reads the table in blocks and passes each one to `fun`.
pub fn fold_all(pool: Pool, initial: a, fun: fn(a, List(Book)) -> a) -> a {
  fold_after(pool, 0, initial, fun)
}

fn fold_after(pool: Pool, after: Int, acc: a, fun: fn(a, List(Book)) -> a) -> a {
  let books = repository.find_page(pool, after, block_size)
  case list.last(books) {
    Ok(last) -> fold_after(pool, last.id, fun(acc, books), fun)
    Error(_) -> acc
  }
}
