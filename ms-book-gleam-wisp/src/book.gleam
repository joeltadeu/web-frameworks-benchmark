import book/controller
import book/repository
import gleam/erlang/process
import logging
import mist
import wisp
import wisp/wisp_mist

pub fn main() {
  logging.configure()
  logging.set_level(logging.Warning)
  let assert Ok(pool) = repository.start_pool()
  let assert Ok(_) =
    controller.handle(_, pool)
    |> wisp_mist.handler(wisp.random_string(64))
    |> mist.new
    |> mist.bind("0.0.0.0")
    |> mist.port(8080)
    |> mist.start
  process.sleep_forever()
}
