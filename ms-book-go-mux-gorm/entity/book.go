package entity

import (
	"ms-book-go-mux-gorm/types"
)

type Book struct {
	ID              int        `json:"id"`
	Title           string     `json:"title"`
	Isbn            string     `json:"isbn"`
	PublicationDate types.Date `json:"publicationDate"`
	LanguageId      int        `json:"languageId"`
	NumPages        int        `json:"numPages"`
	PublisherId     int        `json:"publisherId"`
}

type Tabler interface {
	TableName() string
}

// TableName overrides the table name used by User to `profiles`
func (Book) TableName() string {
	return "book"
}
