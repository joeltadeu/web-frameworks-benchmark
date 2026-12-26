package com.performance.book.controller;

import com.performance.book.model.Book;
import com.performance.book.service.BookService;
import io.micronaut.core.annotation.Nullable;
import io.micronaut.http.annotation.Controller;
import io.micronaut.http.annotation.Get;
import io.micronaut.http.annotation.QueryValue;
import io.micronaut.scheduling.TaskExecutors;
import io.micronaut.scheduling.annotation.ExecuteOn;

import java.util.List;
import java.util.Optional;

// BLOCKING runs on virtual threads; without it JDBC would block the Netty event loop
@Controller("/v1/books")
@ExecuteOn(TaskExecutors.BLOCKING)
public class BookController {
    protected final BookService service;

    public BookController(BookService service) {
        this.service = service;
    }

    @Get("/{id}")
    public Optional<Book> findById(Long id) {
        return service.findById(id);
    }

    @Get("{?after,limit}")
    public List<Book> find(@QueryValue(defaultValue = "0") long after, @Nullable @QueryValue Integer limit) {
        return limit == null ? service.findAll() : service.findPage(after, limit);
    }
}
