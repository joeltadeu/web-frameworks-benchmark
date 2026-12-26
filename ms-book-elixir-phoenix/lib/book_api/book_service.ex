defmodule BookApi.BookService do
  alias BookApi.BookRepository

  def find_by_id(id), do: BookRepository.find_by_id(id)

  def find_page(after_id, limit), do: BookRepository.find_page(after_id, limit |> max(1) |> min(1000))

  def reduce_all(acc, fun), do: BookRepository.reduce_all(acc, fun)
end
