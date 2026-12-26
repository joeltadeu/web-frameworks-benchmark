import book/model.{type Book}
import book/repository.{type Pool}
import book/service
import gleam/bytes_tree.{type BytesTree}
import gleam/http.{Get}
import gleam/int
import gleam/json
import gleam/list
import gleam/result
import gleam/string
import wisp.{type Request, type Response}

pub fn handle(request: Request, pool: Pool) -> Response {
  use <- wisp.rescue_crashes
  case wisp.path_segments(request) {
    ["v1", "books"] -> {
      use <- wisp.require_method(request, Get)
      find_books(request, pool)
    }
    ["v1", "books", id] -> {
      use <- wisp.require_method(request, Get)
      find_by_id(id, pool)
    }
    _ -> wisp.not_found()
  }
}

fn find_by_id(id: String, pool: Pool) -> Response {
  case int.parse(id) |> result.try(service.find_by_id(pool, _)) {
    Ok(book) -> model.to_json(book) |> json.to_string |> wisp.json_response(200)
    Error(_) -> wisp.not_found()
  }
}

fn find_books(request: Request, pool: Pool) -> Response {
  let query = wisp.get_query(request)
  let after = list.key_find(query, "after") |> result.unwrap("0") |> int.parse
  case list.key_find(query, "limit") |> result.map(int.parse), after {
    Error(_), _ -> find_all(pool)
    Ok(Ok(limit)), Ok(after) ->
      service.find_page(pool, after, limit)
      |> json.array(model.to_json)
      |> json.to_string
      |> wisp.json_response(200)
    _, _ -> wisp.bad_request("after and limit must be numbers")
  }
}

fn find_all(pool: Pool) -> Response {
  let #(body, separator) =
    service.fold_all(pool, #(bytes_tree.new(), "["), append_books)
  let body = case separator {
    "[" -> bytes_tree.from_string("[]")
    _ -> bytes_tree.append_string(body, "]")
  }
  wisp.response(200)
  |> wisp.set_header("content-type", "application/json")
  |> wisp.set_body(wisp.Bytes(body))
}

fn append_books(
  state: #(BytesTree, String),
  books: List(Book),
) -> #(BytesTree, String) {
  let #(body, separator) = state
  let text =
    books
    |> list.map(fn(book) { model.to_json(book) |> json.to_string })
    |> string.join(",")
  #(bytes_tree.append_string(body, separator <> text), ",")
}
