package main

import (
	"log"

	"github.com/gofiber/fiber/v3"

	"ms-book-go-fiber/controller"
	"ms-book-go-fiber/repository"
	"ms-book-go-fiber/service"
)

func main() {
	books, err := repository.New()
	if err != nil {
		log.Fatal(err)
	}
	app := fiber.New()
	controller.New(service.New(books)).Register(app)
	log.Fatal(app.Listen(":8080", fiber.ListenConfig{DisableStartupMessage: true}))
}
