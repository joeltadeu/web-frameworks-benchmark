defmodule BookApi.Application do
  use Application

  @impl true
  def start(_type, _args) do
    Supervisor.start_link([BookApi.Repo, BookApiWeb.Endpoint], strategy: :one_for_one)
  end
end
