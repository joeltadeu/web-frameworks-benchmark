defmodule BookApiWeb.Router do
  use Phoenix.Router, helpers: false

  import Plug.Conn

  pipeline :api do
    plug :fetch_query_params
  end

  scope "/v1/books", BookApiWeb do
    pipe_through :api

    get "/", BookController, :index
    get "/:id", BookController, :show
  end
end
