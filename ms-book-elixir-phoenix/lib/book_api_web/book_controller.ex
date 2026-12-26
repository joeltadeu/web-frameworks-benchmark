defmodule BookApiWeb.BookController do
  use Phoenix.Controller, formats: [:json]

  import Plug.Conn

  alias BookApi.{Book, BookService}

  def show(conn, %{"id" => id}) do
    with {id, ""} <- Integer.parse(id),
         %Book{} = book <- BookService.find_by_id(id) do
      json(conn, book)
    else
      _ -> not_found(conn)
    end
  end

  def index(conn, %{"limit" => limit} = params) do
    with {limit, ""} <- Integer.parse(limit),
         {after_id, ""} <- Integer.parse(Map.get(params, "after", "0")) do
      json(conn, BookService.find_page(after_id, limit))
    else
      _ -> conn |> put_status(400) |> json(%{error: "after and limit must be numbers"})
    end
  end

  def index(conn, _params) do
    conn = conn |> put_resp_content_type("application/json") |> send_chunked(200)

    {conn, separator} =
      BookService.reduce_all({conn, "["}, fn books, {conn, separator} ->
        {:ok, conn} = chunk(conn, [separator | Enum.map_intersperse(books, ",", &JSON.encode_to_iodata!/1)])
        {conn, ","}
      end)

    {:ok, conn} = chunk(conn, if(separator == "[", do: "[]", else: "]"))
    conn
  end

  defp not_found(conn), do: conn |> put_status(404) |> json(%{error: "Book not found"})
end
