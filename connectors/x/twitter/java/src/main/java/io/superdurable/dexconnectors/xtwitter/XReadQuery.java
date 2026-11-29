// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xtwitter;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.function.BiFunction;
import java.util.function.Function;

final class XReadQuery<I, O> implements Query<I, O> {
    private final XClient client;
    private final String operation;
    private final String successBranch;
    private final O empty;
    private final Function<I, String> pathForInput;
    private final BiFunction<JsonNode, I, O> project;
    private final QueryDefinition definition;

    XReadQuery(
            XClient client,
            String operation,
            String successBranch,
            O empty,
            Function<I, String> pathForInput,
            BiFunction<JsonNode, I, O> project) {
        this.client = client;
        this.operation = operation;
        this.successBranch = successBranch;
        this.empty = empty;
        this.pathForInput = pathForInput;
        this.project = project;
        definition = XClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    public QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        String path = input == null ? null : pathForInput.apply(input);
        if (path == null)
            return failed("defect", FailureKind.VALIDATION, "Invalid X resource or cursor");
        SecretString token;
        try {
            token = client.resolveToken(call);
        } catch (IOException | RuntimeException unavailable) {
            return credentialFailure();
        }
        if (token == null || !ProviderHttp.isHeaderSafeCredential(token.reveal()))
            return credentialFailure();
        try (ProviderHttpResponse response = client.get(path, token)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            String body = null;
            boolean oversized = false;
            try {
                body =
                        new String(
                                response.readBoundedBody(client.byteLimit()),
                                StandardCharsets.UTF_8);
            } catch (BodyTooLargeException tooLarge) {
                oversized = true;
            } catch (IOException interrupted) {
                /* HTTP status still determines the outcome of an unsuccessful response. */
            }
            if (body != null && body.contains(token.reveal())) return credentialFailure();
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status == 404 && !operation.equals("searchRecentPosts"))
                return failed("notFound", FailureKind.NOT_FOUND, "X resource was not found");
            if (status != 200)
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "X rejected the HTTP request");
            if (oversized)
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "X response exceeded the configured limit");
            if (body == null) return retry(FailureKind.TRANSPORT, Duration.ZERO);
            try {
                JsonNode document = XClient.JSON.readTree(body);
                if (!operation.equals("searchRecentPosts")) {
                    FailureKind problem =
                            XQueries.lookupProblem(document, operation.equals("getUser"));
                    if (problem != null)
                        return failed(
                                problem == FailureKind.NOT_FOUND ? "notFound" : "providerRejected",
                                problem,
                                "X did not expose the requested resource");
                }
                return QueryAttempt.branch(
                        successBranch, project.apply(document, input), Receipt.empty(), null);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed(
                        "invalidResponse", FailureKind.PROTOCOL, "X returned invalid metadata");
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
    }

    private QueryAttempt<O> credentialFailure() {
        return failed("defect", FailureKind.AUTHENTICATION, "X credential unavailable or unsafe");
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, empty, Receipt.empty(), new Failure(kind, "x-twitter", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "x-twitter", operation, "X request must be retried"), delay);
    }
}
