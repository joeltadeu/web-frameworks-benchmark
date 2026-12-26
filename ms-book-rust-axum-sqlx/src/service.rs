use futures_util::Stream;
use sqlx::Error;

use crate::model::Book;
use crate::repository::BookRepository;

#[derive(Clone)]
pub struct BookService {
    repository: BookRepository,
}

impl BookService {
    pub fn new(repository: BookRepository) -> Self {
        Self { repository }
    }

    pub async fn find_by_id(&self, id: i32) -> Result<Option<Book>, Error> {
        self.repository.find_by_id(id).await
    }

    pub async fn find_page(&self, after: i32, limit: i64) -> Result<Vec<Book>, Error> {
        self.repository.find_page(after, limit.clamp(1, 1000)).await
    }

    pub fn find_all(&self) -> impl Stream<Item = Vec<Result<Book, Error>>> + Send + '_ {
        self.repository.find_all()
    }
}
