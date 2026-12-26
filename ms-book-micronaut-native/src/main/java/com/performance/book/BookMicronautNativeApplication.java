package com.performance.book;

import io.micronaut.runtime.Micronaut;

public class BookMicronautNativeApplication {

    public static void main(String[] args) {
        Micronaut.run(BookMicronautNativeApplication.class, args);
    }
}