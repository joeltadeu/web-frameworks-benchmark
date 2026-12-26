use rocket::{Build, Config, Rocket, routes};

use crate::connection;
use crate::sample::handler::{find_books, get_book};

pub fn create_routes() -> Rocket<Build> {
    let config = Config::figment()
        .merge(("address", "0.0.0.0"))
        .merge(("port", 8080))
        .merge(("log_level", "off"));
    rocket::custom(config)
        .manage(connection::init_pool())
        .mount("/v1/books", routes![find_books, get_book])
}
