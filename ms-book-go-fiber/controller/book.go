package controller

import (
	"bufio"
	"encoding/json"
	"errors"
	"log"

	"github.com/gofiber/fiber/v3"

	"ms-book-go-fiber/model"
	"ms-book-go-fiber/repository"
	"ms-book-go-fiber/service"
)

type BookController struct {
	service *service.BookService
}

func New(service *service.BookService) *BookController {
	return &BookController{service: service}
}

func (b *BookController) Register(app *fiber.App) {
	app.Get("/v1/books/:id<int>", b.findByID)
	app.Get("/v1/books", b.find)
}

func (b *BookController) findByID(c fiber.Ctx) error {
	book, err := b.service.FindByID(fiber.Params[int](c, "id"))
	if errors.Is(err, repository.ErrNotFound) {
		return fiber.ErrNotFound
	}
	if err != nil {
		return err
	}
	return c.JSON(book)
}

func (b *BookController) find(c fiber.Ctx) error {
	if c.Query("limit") == "" {
		return b.streamAll(c)
	}
	books, err := b.service.FindPage(fiber.Query[int](c, "after"), fiber.Query[int](c, "limit"))
	if err != nil {
		return err
	}
	return c.JSON(books)
}

func (b *BookController) streamAll(c fiber.Ctx) error {
	c.Set(fiber.HeaderContentType, fiber.MIMEApplicationJSON)
	return c.SendStreamWriter(func(w *bufio.Writer) {
		encoder := json.NewEncoder(w)
		separator := byte('[')
		err := b.service.FindAll(func(book model.Book) error {
			w.WriteByte(separator)
			separator = ','
			return encoder.Encode(book)
		})
		if err != nil {
			log.Println(err)
			return // no closing bracket: the client sees truncated JSON, not a silent short list
		}
		if separator == '[' {
			w.WriteByte(separator)
		}
		w.WriteByte(']')
	})
}
