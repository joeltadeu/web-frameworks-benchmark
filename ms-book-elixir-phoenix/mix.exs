defmodule BookApi.MixProject do
  use Mix.Project

  def project do
    [
      app: :book_api,
      version: "1.0.0",
      elixir: "~> 1.20",
      deps: deps(),
      releases: [book_api: [include_executables_for: [:unix], strip_beams: true]]
    ]
  end

  def application do
    [mod: {BookApi.Application, []}, extra_applications: [:logger]]
  end

  defp deps do
    [
      {:phoenix, "~> 1.8.19"},
      {:bandit, "~> 1.16"},
      {:ecto_sql, "~> 3.15"},
      {:myxql, "~> 0.9.0"}
    ]
  end
end
