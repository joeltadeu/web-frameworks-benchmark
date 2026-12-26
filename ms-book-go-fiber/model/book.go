package model

// Book is read without parseTime, so MySQL's yyyy-MM-dd text goes straight to JSON
type Book struct {
	ID              int    `json:"id"`
	Title           string `json:"title"`
	Isbn            string `json:"isbn"`
	LanguageID      int    `json:"languageId"`
	NumPages        int    `json:"numPages"`
	PublicationDate string `json:"publicationDate"`
	PublisherID     int    `json:"publisherId"`
}
