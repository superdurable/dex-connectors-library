// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lucid;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.function.Function;

final class DocumentQuery<I, O> implements Query<I, O> {
    private final LucidClient client;
    private final String operation;
    private final String successBranch;
    private final O empty;

    interface Decoder<I, O> {
        O decode(I input, JsonNode body, String link);
    }

    private final Function<I, String> pathForInput;
    private final Function<I, byte[]> bodyForInput;
    private final Decoder<I, O> project;
    private final QueryDefinition definition;

    DocumentQuery(
            LucidClient client,
            String operation,
            String successBranch,
            O empty,
            Function<I, String> pathForInput,
            Function<I, byte[]> bodyForInput,
            Decoder<I, O> project) {
        this.client = client;
        this.operation = operation;
        this.successBranch = successBranch;
        this.empty = empty;
        this.pathForInput = pathForInput;
        this.project = project;
        this.bodyForInput = bodyForInput;
        definition = LucidClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    public QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        String path = input == null ? null : pathForInput.apply(input);
        if (path == null)
            return failed(
                    "defect",
                    FailureKind.VALIDATION,
                    "Invalid document ID, keywords or page token");
        SecretString token;
        try {
            token = client.resolveToken(call);
        } catch (IOException | RuntimeException unavailable) {
            return credentialFailure();
        }
        if (token == null || !ProviderHttp.isHeaderSafeCredential(token.reveal()))
            return credentialFailure();
        try (ProviderHttpResponse response =
                client.request(path, bodyForInput.apply(input), token)) {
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
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status == 404 && operation.equals("getDocument"))
                return failed(
                        "notFound",
                        FailureKind.PROVIDER_REJECTION,
                        "Lucid reported the document missing");
            if (status != 200)
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Lucid rejected the HTTP request");
            if (oversized)
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Lucid response exceeded the configured limit");
            if (body == null) return retry(FailureKind.TRANSPORT, Duration.ZERO);
            try {
                return QueryAttempt.branch(
                        successBranch,
                        project.decode(
                                input,
                                LucidClient.JSON.readTree(body),
                                response.getHeaders().first("Link")),
                        Receipt.empty(),
                        null);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed(
                        "invalidResponse",
                        FailureKind.PROTOCOL,
                        "Lucid returned invalid document metadata or pagination");
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
    }

    private QueryAttempt<O> credentialFailure() {
        return failed(
                "defect", FailureKind.AUTHENTICATION, "Lucid credential unavailable or unsafe");
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, empty, Receipt.empty(), new Failure(kind, "lucid", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "lucid", operation, "Lucid request must be retried"), delay);
    }
}
