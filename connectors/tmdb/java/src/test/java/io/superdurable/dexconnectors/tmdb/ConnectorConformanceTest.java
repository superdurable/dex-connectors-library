// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/tmdb/scenarios.json",
                "https://api.themoviedb.org",
                "tmdb",
                new HashSet<>(
                        Arrays.asList(
                                "searchMovies",
                                "getMovie",
                                "searchTV",
                                "getTV",
                                "searchPeople",
                                "getPerson")),
                "test-secret-token",
                "searchTV-missing-key",
                "getMovie-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        TMDBClient client =
                new TMDBClient(credentials, "https://api.themoviedb.org/3", transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "searchMovies":
                return client.searchMovies()
                        .invoke(call, TMDBClient.JSON.treeToValue(input, SearchMoviesInput.class));
            case "getMovie":
                return client.getMovie()
                        .invoke(call, TMDBClient.JSON.treeToValue(input, GetMovieInput.class));
            case "searchTV":
                return client.searchTV()
                        .invoke(call, TMDBClient.JSON.treeToValue(input, SearchTVInput.class));
            case "getTV":
                return client.getTV()
                        .invoke(call, TMDBClient.JSON.treeToValue(input, GetTVInput.class));
            case "searchPeople":
                return client.searchPeople()
                        .invoke(call, TMDBClient.JSON.treeToValue(input, SearchPeopleInput.class));
            case "getPerson":
                return client.getPerson()
                        .invoke(call, TMDBClient.JSON.treeToValue(input, GetPersonInput.class));
            default:
                throw new AssertionError("Unknown TMDB operation");
        }
    }
}
