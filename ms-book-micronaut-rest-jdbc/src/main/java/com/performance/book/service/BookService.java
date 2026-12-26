package com.performance.book.service;

import com.performance.book.model.Book;
import com.performance.book.repository.BookRepository;
import jakarta.inject.Singleton;

import java.util.List;
import java.util.Optional;

@Singleton
public class BookService {
    private final BookRepository repository;

    public BookService(BookRepository repository) {
        this.repository = repository;
    }

    public Optional<Book> findById(Long id) {
        return repository.findById(id);
    }

    public List<Book> findPage(long after, int limit) {
        return repository.findPage(after, Math.clamp(limit, 1, 1000));
    }

    public List<Book> findAll() {
        return repository.findAll();
    }
}
