// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.function.*;

final class CmsQuery<I, O> implements Query<I, O> {
    private static final java.util.regex.Pattern OBJECT_ID =
            java.util.regex.Pattern.compile("[a-fA-F0-9]{24}");
    private final WebflowClient client;
    private final String operation;
    private final String branch;
    private final boolean hasNotFound;
    private final String shape;
    private final String invalidInput;
    private final String incomplete;
    private final Function<I, String> requestPath;
    private final Function<JsonNode, O> output;
    private final QueryDefinition definition;

    CmsQuery(
            WebflowClient client,
            String operation,
            String branch,
            boolean hasNotFound,
            String shape,
            String invalidInput,
            String incomplete,
            Function<I, String> requestPath,
            Function<JsonNode, O> output) {
        this.client = client;
        this.operation = operation;
        this.branch = branch;
        this.hasNotFound = hasNotFound;
        this.shape = shape;
        this.invalidInput = invalidInput;
        this.incomplete = incomplete;
        this.requestPath = requestPath;
        this.output = output;
        this.definition = WebflowClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    public QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        String path = input == null ? null : requestPath.apply(input);
        if (path == null) return failed("defect", FailureKind.VALIDATION, invalidInput);
        try (ProviderHttpResponse response = client.send(client.resolveToken(call), path)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429)
                return retry(FailureKind.RATE_LIMIT, "provider is temporarily unavailable", delay);
            if (status == 408 || status == 409 || status >= 500)
                return retry(
                        FailureKind.AVAILABILITY, "provider is temporarily unavailable", delay);
            if (status == 404 && hasNotFound)
                return failed("notFound", FailureKind.NOT_FOUND, "resource was not found");
            if (status != 200)
                return failed(
                        "providerRejected",
                        statusKind(status),
                        "provider rejected the request with HTTP " + status);
            byte[] bytes;
            try {
                bytes = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "provider response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(
                        FailureKind.AVAILABILITY,
                        "provider response was interrupted",
                        Duration.ZERO);
            }
            JsonNode wire;
            try {
                wire = WebflowClient.JSON.readTree(new String(bytes, StandardCharsets.UTF_8));
                if (wire == null || wire.isMissingNode()) throw new IOException("empty JSON");
            } catch (IOException invalid) {
                return failed(
                        "invalidResponse",
                        FailureKind.PROTOCOL,
                        "provider returned malformed JSON");
            }
            JsonNode field = wire.path(shape);
            boolean valid = !field.isMissingNode() && !field.isNull();
            if ("id".equals(shape)) valid = field.isTextual() && !field.textValue().isEmpty();
            if ("items".equals(shape)) valid = field.isArray();
            if (!valid) return failed("invalidResponse", FailureKind.PROTOCOL, incomplete);
            return QueryAttempt.branch(branch, output.apply(wire), Receipt.empty(), null);
        } catch (WebflowClient.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, invalid.getMessage());
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, "provider request failed", Duration.ZERO);
        }
    }

    static boolean validId(String id) {
        return id != null && OBJECT_ID.matcher(id).matches();
    }

    static String itemPath(GetCollectionItemInput input, String suffix) {
        if (!validId(input.collectionId) || !validId(input.itemId)) return null;
        return "/collections/" + input.collectionId + "/items/" + input.itemId + suffix;
    }

    static String pagePath(ListCollectionItemsInput input, String suffix) {
        if (!validId(input.collectionId)
                || input.limit < 0
                || input.limit > 100
                || input.offset < 0) return null;
        String path = "/collections/" + input.collectionId + "/items" + suffix;
        if (input.limit > 0) path += "?limit=" + input.limit;
        if (input.offset > 0) path += (input.limit > 0 ? "&" : "?") + "offset=" + input.offset;
        return path;
    }

    private static FailureKind statusKind(int status) {
        switch (status) {
            case 400:
            case 422:
                return FailureKind.VALIDATION;
            case 401:
                return FailureKind.AUTHENTICATION;
            case 403:
                return FailureKind.AUTHORIZATION;
            default:
                return FailureKind.PROVIDER_REJECTION;
        }
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                output.apply(null),
                Receipt.empty(),
                new Failure(kind, "webflow", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "webflow", operation, message), delay);
    }
}
