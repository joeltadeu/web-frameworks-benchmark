mod connection;
mod sample;
mod schema;

#[rocket::launch]
fn rocket() -> _ {
    sample::router::create_routes()
}
