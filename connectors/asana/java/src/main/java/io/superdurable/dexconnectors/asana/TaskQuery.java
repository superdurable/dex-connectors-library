// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.function.Function;

final class TaskQuery<I, O> implements Query<I, O> {
    private final AsanaClient client;
    private final String operation;
    private final String success;
    private final O empty;
    private final Function<I, String> path;
    private final Function<I, String> objectId;
    private final Function<JsonNode, O> decode;
    private final QueryDefinition definition;

    TaskQuery(
            AsanaClient client,
            String operation,
            String success,
            O empty,
            Function<I, String> path,
            Function<I, String> objectId,
            Function<JsonNode, O> decode) {
        this.client = client;
        this.operation = operation;
        this.success = success;
        this.empty = empty;
        this.path = path;
        this.objectId = objectId;
        this.decode = decode;
        this.definition = AsanaClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    public QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        String target = input == null ? null : path.apply(input);
        if (target == null)
            return failed(
                    "defect",
                    FailureKind.VALIDATION,
                    "Invalid Asana task selector or page filter",
                    Receipt.empty());
        SecretString token;
        try {
            token = client.resolveToken(call);
        } catch (IOException | RuntimeException error) {
            if (terminalCredential(error)) return authentication();
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
        if (token == null
                || token.reveal().isEmpty()
                || !ProviderHttp.isHeaderSafeCredential(token.reveal())) return authentication();
        try (ProviderHttpResponse response = client.get(target, token)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            Receipt receipt =
                    new Receipt(
                            call.getId(),
                            "asana",
                            Rfc3339NanoTimestamp.now(),
                            call.getIdempotencyKey(),
                            objectId.apply(input),
                            "",
                            null);
            if (status == 404)
                return failed(
                        "notFound",
                        FailureKind.NOT_FOUND,
                        "Asana task or project is missing or inaccessible",
                        receipt);
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status >= 400)
                return failed(
                        "providerRejected",
                        rejection(status),
                        "Asana rejected the task read",
                        receipt);
            if (status < 200 || status >= 300)
                return failed(
                        "invalidResponse",
                        FailureKind.PROTOCOL,
                        "Unexpected Asana HTTP status",
                        receipt);
            String body;
            try {
                body =
                        new String(
                                response.readBoundedBody(client.byteLimit()),
                                StandardCharsets.UTF_8);
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Asana response exceeds the configured limit",
                        receipt);
            }
            if (!body.contains(token.reveal())) {
                try {
                    return QueryAttempt.branch(
                            success, decode.apply(AsanaClient.JSON.readTree(body)), receipt, null);
                } catch (IOException | IllegalArgumentException | DateTimeException malformed) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "Invalid Asana task response",
                            receipt);
                }
            }
            return failed(
                    "invalidResponse",
                    FailureKind.PROTOCOL,
                    "Asana returned credential material",
                    receipt);
        } catch (IOException unavailable) {
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
    }

    private static FailureKind rejection(int status) {
        switch (status) {
            case 400:
                return FailureKind.VALIDATION;
            case 401:
                return FailureKind.AUTHENTICATION;
            case 402:
            case 403:
                return FailureKind.AUTHORIZATION;
            case 409:
                return FailureKind.CONFLICT;
            default:
                return FailureKind.PROVIDER_REJECTION;
        }
    }

    private QueryAttempt<O> authentication() {
        return failed(
                "defect",
                FailureKind.AUTHENTICATION,
                "Asana credential unavailable or unsafe",
                Receipt.empty());
    }

    private QueryAttempt<O> failed(
            String branch, FailureKind kind, String message, Receipt receipt) {
        return QueryAttempt.branch(
                branch, empty, receipt, new Failure(kind, "asana", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "asana", operation, "Asana task read must be retried"), delay);
    }

    private static boolean terminalCredential(Throwable error) {
        Set<Throwable> visited =
                Collections.newSetFromMap(new IdentityHashMap<Throwable, Boolean>());
        for (Throwable cause = error;
                cause != null && visited.add(cause);
                cause = cause.getCause()) {
            if (cause instanceof ReauthorizationRequiredException
                    || cause instanceof ObjectNotFoundException
                    || cause instanceof ConnectionNotSelectedException
                    || cause instanceof CredentialBrokerRejectedException) return true;
            if (cause instanceof IllegalArgumentException
                    && ("project credential decoding failed".equals(cause.getMessage())
                            || "shared project credential decoding failed"
                                    .equals(cause.getMessage()))) return true;
        }
        return false;
    }
}
