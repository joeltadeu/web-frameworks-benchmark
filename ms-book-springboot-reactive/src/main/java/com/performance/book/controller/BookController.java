package com.performance.book.controller;

import java.util.List;
import com.performance.book.model.Book;
import com.performance.book.service.BookService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

@RestController
@RequestMapping("/v1/books")
@RequiredArgsConstructor
public class BookController {

    private final BookService service;

    @GetMapping
    public Flux<Book> findAll() {
        return service.findAll();
    }

    // A page is written once as a list, not book by book
    @GetMapping(params = "limit")
    public Mono<List<Book>> findPage(@RequestParam(defaultValue = "0") long after, @RequestParam int limit) {
        return service.findPage(after, limit);
    }

    @GetMapping("/{id}")
    public Mono<Book> findById(@PathVariable Long id) {
        return service.findById(id);
    }
}
