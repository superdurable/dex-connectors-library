// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.Duration;
import java.util.function.Function;

final class RecordQuery<I, O> implements Query<I, O> {
    private final CloseClient client;
    private final String operation;
    private final String success;
    private final O empty;
    private final QueryDefinition definition;

    private final Function<I, String> path;
    private final Function<JsonNode, O> decode;

    RecordQuery(
            CloseClient client,
            String operation,
            String success,
            O empty,
            Function<I, String> path,
            Function<JsonNode, O> decode) {
        this.client = client;
        this.operation = operation;
        this.success = success;
        this.empty = empty;
        this.path = path;
        this.decode = decode;
        definition = CloseClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        if (input == null) return failed("defect", FailureKind.VALIDATION, "Missing Close input");
        String path;
        try {
            path = this.path.apply(input);
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.VALIDATION, "Invalid Close filters");
        }
        try (ProviderHttpResponse response = client.send(call, "GET", path, null)) {
            if (response.getStatusCode() != 200) return classify(response);
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "provider response exceeded configured limit");
            } catch (IOException interrupted) {
                return retry(
                        FailureKind.AVAILABILITY,
                        "provider response was interrupted",
                        Duration.ZERO);
            }
            try {
                return QueryAttempt.branch(
                        success,
                        decode.apply(
                                CloseClient.JSON.readTree(
                                        new String(body, java.nio.charset.StandardCharsets.UTF_8))),
                        Receipt.empty());
            } catch (IOException | IllegalArgumentException invalid) {
                return failed(
                        "invalidResponse", FailureKind.PROTOCOL, "provider returned unusable JSON");
            }
        } catch (CloseClient.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "connection credentials are unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, "provider request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<O> classify(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT,
                    "provider rate limit",
                    CloseClient.retryDelay(response));
        if (status == 408 || status == 409 || status >= 500)
            return retry(
                    FailureKind.AVAILABILITY,
                    "provider temporarily unavailable",
                    CloseClient.retryDelay(response));
        if (status == 404 && success.equals("found"))
            return failed("notFound", FailureKind.NOT_FOUND, "provider resource was not found");
        if (status == 401)
            return failed(
                    "providerRejected",
                    FailureKind.AUTHENTICATION,
                    "provider rejected the API key");
        if (status == 403)
            return failed(
                    "providerRejected", FailureKind.AUTHORIZATION, "provider denied the request");
        return failed(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                "provider rejected HTTP " + status);
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, empty, Receipt.empty(), new Failure(kind, "close", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "close", operation, message), delay);
    }
}
