defmodule BookApi.Book do
  use Ecto.Schema

  schema "book" do
    field :title, :string
    field :isbn, :string
    field :language_id, :integer
    field :num_pages, :integer
    field :publication_date, :date
    field :publisher_id, :integer
  end

  defimpl JSON.Encoder do
    def encode(book, encoder) do
      JSON.Encoder.encode(
        %{
          id: book.id,
          title: book.title,
          isbn: book.isbn,
          languageId: book.language_id,
          numPages: book.num_pages,
          publicationDate: book.publication_date,
          publisherId: book.publisher_id
        },
        encoder
      )
    end
  end
end
