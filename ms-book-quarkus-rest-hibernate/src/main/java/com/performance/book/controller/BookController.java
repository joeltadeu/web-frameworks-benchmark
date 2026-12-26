package com.performance.book.controller;

import com.performance.book.model.Book;
import com.performance.book.service.BookService;
import io.smallrye.common.annotation.RunOnVirtualThread;
import jakarta.ws.rs.DefaultValue;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.NotFoundException;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.QueryParam;
import jakarta.ws.rs.core.MediaType;

import java.util.List;

@Path("/v1/books")
@Produces(MediaType.APPLICATION_JSON)
@RunOnVirtualThread
public class BookController {

    private final BookService service;

    public BookController(BookService service) {
        this.service = service;
    }

    @GET
    public List<Book> find(@QueryParam("after") @DefaultValue("0") long after, @QueryParam("limit") Integer limit) {
        return limit == null ? service.findAll() : service.findPage(after, limit);
    }

    @GET
    @Path("/{id}")
    public Book findById(@PathParam("id") Long id) {
        return service.findById(id).orElseThrow(NotFoundException::new);
    }
}
