defmodule BookApiWeb.Endpoint do
  use Phoenix.Endpoint, otp_app: :book_api

  plug BookApiWeb.Router
end
