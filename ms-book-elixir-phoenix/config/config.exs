import Config

config :book_api, ecto_repos: [BookApi.Repo]

config :book_api, BookApi.Repo,
  url: "ecto://root:root@book-mysql-db:3306/performance-books",
  pool_size: 32,
  # by default requests are dropped after waiting 50 ms for a connection; here they wait, as in the other services
  queue_target: 5_000,
  queue_interval: 5_000,
  log: false

config :book_api, BookApiWeb.Endpoint,
  adapter: Bandit.PhoenixAdapter,
  http: [ip: {0, 0, 0, 0}, port: 8080],
  server: true,
  render_errors: [formats: [json: BookApiWeb.ErrorJSON], layout: false]

config :phoenix, :json_library, JSON
config :phoenix, :logger, false
config :logger, level: :warning
