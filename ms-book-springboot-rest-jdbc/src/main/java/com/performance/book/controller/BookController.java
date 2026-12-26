package com.performance.book.controller;

import com.performance.book.model.Book;
import com.performance.book.service.BookService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.stream.Stream;

@RestController
@RequestMapping("/v1/books")
@RequiredArgsConstructor
public class BookController {
    private final BookService service;

    // Jackson writes the stream row by row and closes it, so the table is never held in memory
    @GetMapping
    public Stream<Book> findAll() {
        return service.findAll();
    }

    @GetMapping(params = "limit")
    public List<Book> findPage(@RequestParam(defaultValue = "0") long after, @RequestParam int limit) {
        return service.findPage(after, limit);
    }

    @GetMapping("/{id}")
    public Book findById(@PathVariable Long id) {
        return service.findById(id);
    }
}
