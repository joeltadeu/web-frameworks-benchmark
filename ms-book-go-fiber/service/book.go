package service

import (
	"ms-book-go-fiber/model"
	"ms-book-go-fiber/repository"
)

const maxPage = 1000

type BookService struct {
	repository *repository.BookRepository
}

func New(repository *repository.BookRepository) *BookService {
	return &BookService{repository: repository}
}

func (s *BookService) FindByID(id int) (model.Book, error) {
	return s.repository.FindByID(id)
}

func (s *BookService) FindPage(after, limit int) ([]model.Book, error) {
	return s.repository.FindPage(after, min(max(limit, 1), maxPage))
}

func (s *BookService) FindAll(visit func(model.Book) error) error {
	return s.repository.FindAll(visit)
}
