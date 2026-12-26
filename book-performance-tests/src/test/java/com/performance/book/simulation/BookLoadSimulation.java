package com.performance.book.simulation;

import com.performance.book.config.SimulationConfig;
import com.performance.book.scenario.BookScenario;
import io.gatling.javaapi.core.Simulation;
import io.gatling.javaapi.http.HttpProtocolBuilder;

import static io.gatling.javaapi.core.CoreDsl.atOnceUsers;
import static io.gatling.javaapi.core.CoreDsl.slo;
import static io.gatling.javaapi.http.HttpDsl.http;

public class BookLoadSimulation extends Simulation {
    HttpProtocolBuilder httpProtocol = http
            .baseUrl(SimulationConfig.getBookUrl())
            .acceptHeader("application/json");

    {
        setUp(BookScenario.build().injectOpen(atOnceUsers(SimulationConfig.getUsers())))
                .protocols(httpProtocol)
                .slos(slo.requests().errorRatio().is(0));
    }
}
