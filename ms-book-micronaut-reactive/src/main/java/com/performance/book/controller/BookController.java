package com.performance.book.controller;

import io.micronaut.core.async.annotation.SingleResult;
import io.micronaut.http.annotation.RouteCondition;
import io.micronaut.core.annotation.Nullable;
import java.util.List;
import com.performance.book.model.Book;
import com.performance.book.service.BookService;
import io.micronaut.http.annotation.Controller;
import io.micronaut.http.annotation.Get;
import io.micronaut.http.annotation.QueryValue;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

@Controller("/v1/books")
public class BookController {

    private final BookService service;

    public BookController(BookService service) {
        this.service = service;
    }

    @Get("/{id}")
    public Mono<Book> findById(Long id) {
        return service.findById(id);
    }

    @Get
    @RouteCondition("#{!request.parameters.contains('limit')}")
    public Flux<Book> findAll() {
        return service.findAll();
    }

    // A page is written once as a list; a Flux would send every book in its own network write
    @Get("{?after,limit}")
    @RouteCondition("#{request.parameters.contains('limit')}")
    @SingleResult
    public Mono<List<Book>> findPage(@QueryValue(defaultValue = "0") long after, @Nullable @QueryValue Integer limit) {
        return service.findPage(after, limit);
    }
}
