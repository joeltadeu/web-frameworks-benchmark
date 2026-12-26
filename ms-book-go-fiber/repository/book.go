package repository

import (
	"database/sql"
	"errors"

	_ "github.com/go-sql-driver/mysql"

	"ms-book-go-fiber/model"
)

const (
	poolSize = 32
	dsn      = "root:root@tcp(book-mysql-db:3306)/performance-books"
	columns  = "SELECT id, title, isbn, language_id, num_pages, publication_date, publisher_id FROM book"
)

var ErrNotFound = errors.New("book not found")

type BookRepository struct {
	db         *sql.DB
	byID, page *sql.Stmt
}

func New() (*BookRepository, error) {
	db, err := sql.Open("mysql", dsn)
	if err != nil {
		return nil, err
	}
	db.SetMaxOpenConns(poolSize)
	db.SetMaxIdleConns(poolSize)
	byID, err := db.Prepare(columns + " WHERE id = ?")
	if err != nil {
		return nil, err
	}
	page, err := db.Prepare(columns + " WHERE id > ? ORDER BY id LIMIT ?")
	if err != nil {
		return nil, err
	}
	return &BookRepository{db: db, byID: byID, page: page}, nil
}

func scan(from func(...any) error, b *model.Book) error {
	return from(&b.ID, &b.Title, &b.Isbn, &b.LanguageID, &b.NumPages, &b.PublicationDate, &b.PublisherID)
}

func (r *BookRepository) FindByID(id int) (model.Book, error) {
	var book model.Book
	err := scan(r.byID.QueryRow(id).Scan, &book)
	if errors.Is(err, sql.ErrNoRows) {
		return book, ErrNotFound
	}
	return book, err
}

func (r *BookRepository) FindPage(after, limit int) ([]model.Book, error) {
	rows, err := r.page.Query(after, limit)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	books := make([]model.Book, 0, limit)
	for rows.Next() {
		var book model.Book
		if err := scan(rows.Scan, &book); err != nil {
			return nil, err
		}
		books = append(books, book)
	}
	return books, rows.Err()
}

// FindAll calls visit for each row, so the table is never held in memory
func (r *BookRepository) FindAll(visit func(model.Book) error) error {
	rows, err := r.db.Query(columns)
	if err != nil {
		return err
	}
	defer rows.Close()
	for rows.Next() {
		var book model.Book
		if err := scan(rows.Scan, &book); err != nil {
			return err
		}
		if err := visit(book); err != nil {
			return err
		}
	}
	return rows.Err()
}
