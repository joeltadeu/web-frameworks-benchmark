defmodule BookApi.BookRepository do
  import Ecto.Query

  alias BookApi.{Book, Repo}

  def find_by_id(id), do: Repo.get(Book, id)

  def find_page(after_id, limit) do
    Repo.all(from b in Book, where: b.id > ^after_id, order_by: b.id, limit: ^limit)
  end

  @doc "Calls `fun` with 1000 books at a time, so the table is never held in memory."
  def reduce_all(acc, fun) do
    {:ok, acc} =
      Repo.transaction(
        fn -> Book |> Repo.stream(max_rows: 1000) |> Stream.chunk_every(1000) |> Enum.reduce(acc, fun) end,
        timeout: :infinity
      )

    acc
  end
end
