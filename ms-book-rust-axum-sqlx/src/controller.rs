use axum::body::{Body, Bytes};
use axum::extract::{Path, Query, State};
use axum::http::{StatusCode, header};
use axum::response::{IntoResponse, Response};
use axum::{Json, Router, routing::get};
use futures_util::{StreamExt, stream};
use serde::Deserialize;
use sqlx::Error;

use crate::model::Book;
use crate::service::BookService;

#[derive(Deserialize)]
struct Page {
    #[serde(default)]
    after: i32,
    limit: Option<i64>,
}

pub fn router(service: BookService) -> Router {
    Router::new()
        .route("/v1/books", get(find_books))
        .route("/v1/books/{id}", get(find_by_id))
        .with_state(service)
}

fn internal(_: Error) -> StatusCode {
    StatusCode::INTERNAL_SERVER_ERROR
}

async fn find_by_id(State(service): State<BookService>, Path(id): Path<i32>) -> Result<Json<Book>, StatusCode> {
    service.find_by_id(id).await.map_err(internal)?.map(Json).ok_or(StatusCode::NOT_FOUND)
}

async fn find_books(State(service): State<BookService>, Query(page): Query<Page>) -> Result<Response, StatusCode> {
    match page.limit {
        Some(limit) => Ok(Json(service.find_page(page.after, limit).await.map_err(internal)?).into_response()),
        None => Ok(stream_all(service)),
    }
}

fn stream_all(service: BookService) -> Response {
    let (sender, receiver) = tokio::sync::mpsc::channel::<Result<Bytes, Error>>(4);
    tokio::spawn(async move {
        let mut groups = std::pin::pin!(service.find_all());
        let mut separator = b'[';
        while let Some(books) = groups.next().await {
            let mut buffer = Vec::with_capacity(200 * books.len());
            for book in books {
                match book {
                    Ok(book) => {
                        buffer.push(separator);
                        serde_json::to_writer(&mut buffer, &book).expect("Book always serializes");
                        separator = b',';
                    }
                    Err(error) => {
                        let _ = sender.send(Err(error)).await; // aborts the response
                        return;
                    }
                }
            }
            if sender.send(Ok(buffer.into())).await.is_err() {
                return; // client went away
            }
        }
        let end: &'static [u8] = if separator == b'[' { b"[]" } else { b"]" };
        let _ = sender.send(Ok(Bytes::from_static(end))).await;
    });
    let body = stream::unfold(receiver, |mut receiver| async { receiver.recv().await.map(|item| (item, receiver)) });
    ([(header::CONTENT_TYPE, "application/json")], Body::from_stream(body)).into_response()
}
