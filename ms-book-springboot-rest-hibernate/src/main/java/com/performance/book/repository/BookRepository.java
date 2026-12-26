package com.performance.book.repository;

import com.performance.book.model.Book;
import org.springframework.data.domain.Limit;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Optional;

public interface BookRepository extends JpaRepository<Book, Long> {
    // Without this, Spring Data opens a read-only transaction and sends several extra commands around one SELECT
    @Override
    @Transactional(propagation = Propagation.SUPPORTS)
    Optional<Book> findById(Long id);

    List<Book> findByIdGreaterThanOrderById(long after, Limit limit);
}
