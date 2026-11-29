// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.function.*;

final class CatalogQuery<I, O> implements Query<I, O> {
    private final TMDBClient client;
    private final String operation;
    private final boolean lookup;
    private final Supplier<O> empty;
    private final Function<I, String> requestPath;
    private final BiFunction<I, JsonNode, O> decode;
    private final QueryDefinition definition;

    CatalogQuery(
            TMDBClient client,
            String operation,
            boolean lookup,
            Supplier<O> empty,
            Function<I, String> requestPath,
            BiFunction<I, JsonNode, O> decode) {
        this.client = client;
        this.operation = operation;
        this.lookup = lookup;
        this.empty = empty;
        this.requestPath = requestPath;
        this.decode = decode;
        this.definition = TMDBClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    public QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        String path = input == null ? null : requestPath.apply(input);
        if (path == null)
            return failed("defect", FailureKind.VALIDATION, "Invalid TMDB query input");
        try (ProviderHttpResponse response = client.send(client.resolveKey(call), path)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status == 404 && lookup)
                return failed("notFound", FailureKind.NOT_FOUND, "TMDB record not found");
            if (status != 200)
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "TMDB rejected the request");
            byte[] bytes = response.readBoundedBody(client.byteLimit());
            try {
                JsonNode wire = TMDBClient.JSON.readTree(new String(bytes, StandardCharsets.UTF_8));
                O output = decode.apply(input, wire);
                return QueryAttempt.branch(
                        lookup ? "found" : "searched", output, Receipt.empty(), null);
            } catch (IOException | IllegalArgumentException invalid) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "TMDB response is invalid");
            }
        } catch (TMDBClient.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "TMDB credentials are unavailable");
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "TMDB response exceeded the configured limit");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    static String lookupPath(String resource, long id) {
        return id > 0 ? "/" + resource + "/" + id : null;
    }

    static String searchPath(String resource, String query, long page) {
        if (query == null
                || query.codePoints()
                        .allMatch(ch ->
                                ch == 0x85 || ch >= 9 && ch <= 13 || Character.isSpaceChar(ch))
                || page < 0
                || page > 500) return null;
        try {
            String escaped =
                    java.net.URLEncoder.encode(query, "UTF-8")
                            .replace("*", "%2A")
                            .replace("%7E", "~");
            return "/search/"
                    + resource
                    + "?"
                    + (page == 0 ? "" : "page=" + page + "&")
                    + "query="
                    + escaped;
        } catch (UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                empty.get(),
                Receipt.empty(),
                new Failure(kind, "tmdb", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "tmdb", operation, "TMDB request failed"), delay);
    }
}
