// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.function.Function;

final class HarvestQuery<I, O> implements Query<I, O> {
    interface Decoder<O> {
        O read(JsonNode root) throws IOException;
    }

    private final HarvestClient client;
    private final String operation;
    private final Function<I, String> makePath;
    private final Decoder<O> decode;
    private final O empty;
    private final String success;
    private final boolean hasNotFound;
    private final QueryDefinition definition;

    HarvestQuery(
            HarvestClient client,
            String operation,
            Function<I, String> makePath,
            Decoder<O> decode,
            O empty,
            String success,
            boolean hasNotFound) {
        this.client = client;
        this.operation = operation;
        this.makePath = makePath;
        this.decode = decode;
        this.empty = empty;
        this.success = success;
        this.hasNotFound = hasNotFound;
        definition = HarvestClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        String path = input == null ? null : makePath.apply(input);
        if (path == null)
            return failed("defect", FailureKind.VALIDATION, "Invalid Harvest query input");
        try {
            SecretString key = client.resolveCredentials(call);
            try (ProviderHttpResponse response = client.send("GET", key, path)) {
                int status = response.getStatusCode();
                if (status == 408 || status == 409 || status == 429 || status >= 500) {
                    Duration delay =
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now());
                    return retry(
                            status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                            "Harvest temporarily unavailable",
                            delay);
                }
                if (status == 404 && hasNotFound)
                    return failed(
                            "notFound", FailureKind.NOT_FOUND, "Harvest record was not found");
                if (status != 200)
                    return failed(
                            "providerRejected",
                            status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : FailureKind.PROVIDER_REJECTION,
                            "Harvest rejected the request");
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException limit) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Harvest response exceeded the configured limit");
                }
                try {
                    JsonNode root =
                            HarvestClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                    if (root == null || !root.isObject())
                        throw new IOException("Missing Harvest object");
                    return QueryAttempt.branch(success, decode.read(root), Receipt.empty());
                } catch (IOException invalid) {
                    return failed(
                            "invalidResponse", FailureKind.PROTOCOL, "Invalid Harvest response");
                }
            }
        } catch (HarvestClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, "Harvest credentials are invalid");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, "Harvest request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, empty, Receipt.empty(), new Failure(kind, "harvest", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "harvest", operation, message), delay);
    }
}
