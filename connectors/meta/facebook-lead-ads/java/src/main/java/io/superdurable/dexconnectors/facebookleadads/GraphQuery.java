// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.facebookleadads;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.function.BiFunction;
import java.util.function.Function;

final class GraphQuery<I, O> implements Query<I, O> {
    private final FacebookLeadAdsClient client;
    private final String operation;
    private final String successBranch;
    private final O empty;
    private final Function<I, String> pathForInput;
    private final BiFunction<JsonNode, I, O> project;
    private final QueryDefinition definition;

    GraphQuery(
            FacebookLeadAdsClient client,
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
        definition = FacebookLeadAdsClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    public QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        String path = input == null ? null : pathForInput.apply(input);
        if (path == null)
            return failed(
                    "defect", FailureKind.VALIDATION, "Invalid FacebookLeadAds resource or cursor");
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
            if (body != null && containsAccessToken(body, token.reveal()))
                return credentialFailure();
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status >= 400 && body != null) {
                FailureKind kind = graphRetryKind(body);
                if (kind != null) return retry(kind, delay);
            }
            if (status == 404)
                return failed(
                        "notFound",
                        FailureKind.NOT_FOUND,
                        "FacebookLeadAds resource was not found");
            if (status != 200)
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Meta rejected the HTTP request");
            if (oversized)
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Graph response exceeded the configured limit");
            if (body == null) return retry(FailureKind.TRANSPORT, Duration.ZERO);
            try {
                return QueryAttempt.branch(
                        successBranch,
                        project.apply(FacebookLeadAdsClient.JSON.readTree(body), input),
                        Receipt.empty(),
                        null);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed(
                        "invalidResponse", FailureKind.PROTOCOL, "Meta returned invalid metadata");
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
    }

    private static FailureKind graphRetryKind(String body) {
        try {
            JsonNode error =
                    FacebookLeadAdsQueries.field(
                            FacebookLeadAdsClient.JSON.readTree(body), "error");
            JsonNode code = FacebookLeadAdsQueries.field(error, "code"),
                    transientFlag = FacebookLeadAdsQueries.field(error, "is_transient");
            if (!(code.isMissingNode()
                    || code.isNull()
                    || (code.isIntegralNumber() && code.canConvertToLong()))) return null;
            if (!(transientFlag.isMissingNode()
                    || transientFlag.isNull()
                    || transientFlag.isBoolean())) return null;
            long value = code.asLong();
            if (value == 4
                    || value == 17
                    || value == 32
                    || value == 341
                    || value == 613
                    || value >= 80000 && value <= 80014) return FailureKind.RATE_LIMIT;
            return transientFlag.asBoolean(false) ? FailureKind.AVAILABILITY : null;
        } catch (IOException | IllegalArgumentException malformed) {
            return null;
        }
    }

    private QueryAttempt<O> credentialFailure() {
        return failed(
                "defect",
                FailureKind.AUTHENTICATION,
                "FacebookLeadAds credential unavailable or unsafe");
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                empty,
                Receipt.empty(),
                new Failure(kind, "facebook-lead-ads", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "facebook-lead-ads", operation, "Graph request must be retried"),
                delay);
    }

    private static boolean containsAccessToken(String wire, String token) {
        if (wire.contains(token)) return true;
        if (wire.indexOf('\\') < 0) return false;
        try (com.fasterxml.jackson.core.JsonParser fields =
                FacebookLeadAdsClient.JSON.getFactory().createParser(wire)) {
            com.fasterxml.jackson.core.JsonToken field;
            while ((field = fields.nextToken()) != null) {
                if ((field == com.fasterxml.jackson.core.JsonToken.FIELD_NAME
                                || field == com.fasterxml.jackson.core.JsonToken.VALUE_STRING)
                        && fields.getText().contains(token)) return true;
            }
        } catch (IOException ignored) {
            // The operation classifies malformed provider JSON.
        }
        return false;
    }
}
