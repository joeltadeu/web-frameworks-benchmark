package controller

import (
	"cmp"
	"encoding/json"
	"errors"
	"log"
	"net/http"
	"strconv"

	"ms-book-go-mux-gorm/database"
	"ms-book-go-mux-gorm/entity"

	"github.com/gorilla/mux"
	"gorm.io/gorm"
)

const maxPage = 1000

// GetBooks returns one page when ?limit is present, otherwise every book
func GetBooks(w http.ResponseWriter, r *http.Request) {
	query := r.URL.Query()
	if !query.Has("limit") {
		streamAllBooks(w)
		return
	}
	limit, err := strconv.Atoi(query.Get("limit"))
	after, afterErr := strconv.Atoi(cmp.Or(query.Get("after"), "0"))
	if err != nil || afterErr != nil {
		http.Error(w, "after and limit must be numbers", http.StatusBadRequest)
		return
	}

	books := []entity.Book{}
	err = database.Connector.Where("id > ?", after).Order("id").Limit(min(max(limit, 1), maxPage)).Find(&books).Error
	if err != nil {
		http.Error(w, "database error", http.StatusInternalServerError)
		return
	}
	writeJSON(w, books)
}

// GetBookByID returns book with specific ID
func GetBookByID(w http.ResponseWriter, r *http.Request) {
	id, err := strconv.Atoi(mux.Vars(r)["id"])
	if err != nil {
		http.Error(w, "id must be a number", http.StatusBadRequest)
		return
	}
	var book entity.Book
	err = database.Connector.Take(&book, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		http.NotFound(w, r)
		return
	}
	if err != nil {
		http.Error(w, "database error", http.StatusInternalServerError)
		return
	}
	writeJSON(w, book)
}

// streamAllBooks writes row by row so the table is never held in memory
func streamAllBooks(w http.ResponseWriter) {
	rows, err := database.Connector.Model(&entity.Book{}).Rows()
	if err != nil {
		http.Error(w, "database error", http.StatusInternalServerError)
		return
	}
	defer rows.Close()

	w.Header().Set("Content-Type", "application/json")
	encoder := json.NewEncoder(w)
	separator := []byte("[")
	for rows.Next() {
		var book entity.Book
		if err := database.Connector.ScanRows(rows, &book); err != nil {
			log.Panicln(err) // aborts the connection: headers are already sent
		}
		w.Write(separator)
		encoder.Encode(book)
		separator = []byte(",")
	}
	if err := rows.Err(); err != nil {
		log.Panicln(err)
	}
	if separator[0] == '[' {
		w.Write(separator)
	}
	w.Write([]byte("]"))
}

func writeJSON(w http.ResponseWriter, value any) {
	w.Header().Set("Content-Type", "application/json")
	json.NewEncoder(w).Encode(value)
}
