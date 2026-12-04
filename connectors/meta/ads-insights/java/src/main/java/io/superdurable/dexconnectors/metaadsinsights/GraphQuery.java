// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.metaadsinsights;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressRefusalException;
import io.superdurable.dexconnectors.sdk.providerhttp.BodyTooLargeException;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderTransportException;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.function.BiFunction;
import java.util.function.Function;

final class GraphQuery<Input, Output> implements Query<Input, Output> {
    private static final String PROVIDER = "meta-ads-insights";
    private final MetaAdsInsightsClient client;
    private final String operation;
    private final String successBranch;
    private final Output empty;
    private final Function<Input, String> requestPath;
    private final BiFunction<Input, JsonNode, Output> project;
    private final QueryDefinition definition;

    GraphQuery(MetaAdsInsightsClient client, String operation, String successBranch, Output empty,
            Function<Input, String> requestPath, BiFunction<Input, JsonNode, Output> project) {
        this.client = client;
        this.operation = operation;
        this.successBranch = successBranch;
        this.empty = empty;
        this.requestPath = requestPath;
        this.project = project;
        this.definition = MetaAdsInsightsClient.definition(operation, QueryDefinition.class);
        this.definition.validate();
    }

    @Override public QueryDefinition definition() {
        return definition;
    }

    @Override public QueryAttempt<Output> invoke(Call call, Input input) throws InterruptedException {
        final String path;
        try {
            if (input == null) throw new IllegalArgumentException("Missing Meta query input");
            path = requestPath.apply(input);
        } catch (IllegalArgumentException invalid) {
            return branch("defect", FailureKind.VALIDATION, invalid.getMessage());
        }
        try {
            String token = client.resolveToken(call);
            try (ProviderHttpResponse response = client.send(token, path)) {
                return readResponse(input, response, token);
            }
        } catch (MetaAdsInsightsClient.CredentialFailure unavailable) {
            return credentialFailure();
        } catch (ProviderTransportException unavailable) {
            Integer status = unavailable.getStatusCode();
            if (status != null && status != 200)
                return classifyStatus(status, delay(unavailable.getHeaders()), null);
            return retry(FailureKind.TRANSPORT, "Meta request failed", Duration.ZERO);
        } catch (AddressRefusalException | IOException unavailable) {
            return retry(FailureKind.TRANSPORT, "Meta request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<Output> readResponse(Input input, ProviderHttpResponse response, String token)
            throws InterruptedException {
        int status = response.getStatusCode();
        Duration retryAfter = delay(response.getHeaders());
        final byte[] body;
        try {
            body = response.readBoundedBody(client.byteLimit());
        } catch (BodyTooLargeException oversized) {
            return status == 200
                    ? branch("invalidResponse", FailureKind.RESPONSE_TOO_LARGE,
                            "Meta response exceeded the configured limit")
                    : classifyStatus(status, retryAfter, null);
        } catch (IOException interrupted) {
            return status == 200
                    ? retry(FailureKind.TRANSPORT, "Meta response was interrupted", Duration.ZERO)
                    : classifyStatus(status, retryAfter, null);
        }
        if (new String(body, StandardCharsets.UTF_8).contains(token)) return credentialFailure();
        final JsonNode document;
        try {
            String wire = StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(body)).toString();
            document = MetaAdsInsightsClient.JSON.readTree(wire);
        } catch (IOException malformed) {
            return status == 200 ? protocolFailure() : classifyStatus(status, retryAfter, null);
        }
        if (reflectsToken(document, token)) return credentialFailure();
        if (status != 200) return classifyStatus(status, retryAfter, document);
        if (document == null || !document.isObject()) return protocolFailure();
        try {
            return QueryAttempt.branch(successBranch, project.apply(input, document), Receipt.empty());
        } catch (IllegalArgumentException malformed) {
            return protocolFailure();
        }
    }

    private QueryAttempt<Output> classifyStatus(int status, Duration retryAfter, JsonNode document) {
        if (status == 429) return retry(FailureKind.RATE_LIMIT, "Meta rate limited the request", retryAfter);
        if (status == 408 || status >= 500)
            return retry(FailureKind.AVAILABILITY, "Meta is temporarily unavailable", retryAfter);
        if (status >= 400 && document != null) {
            FailureKind kind = graphRetryKind(document.path("error"));
            if (kind != null) return retry(kind, "Meta Graph API returned a retryable error", retryAfter);
        }
        if (status == 404) return branch("notFound", FailureKind.NOT_FOUND, "Meta did not find the resource");
        return branch("providerRejected", FailureKind.PROVIDER_REJECTION, "Meta rejected HTTP " + status);
    }

    private QueryAttempt<Output> credentialFailure() {
        return branch("defect", FailureKind.AUTHENTICATION, "connection credentials are unavailable or invalid");
    }

    private QueryAttempt<Output> protocolFailure() {
        return branch("invalidResponse", FailureKind.PROTOCOL, "Meta returned invalid metadata");
    }

    private QueryAttempt<Output> branch(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(branch, empty, Receipt.empty(), new Failure(kind, PROVIDER, operation, message));
    }

    private QueryAttempt<Output> retry(FailureKind kind, String message, Duration retryAfter) {
        return QueryAttempt.retry(new Failure(kind, PROVIDER, operation, message), retryAfter);
    }

    private static Duration delay(ProviderHttpHeaders headers) {
        return headers == null ? Duration.ZERO : ProviderHttp.parseRetryAfter(headers.first("Retry-After"), Instant.now());
    }

    private static FailureKind graphRetryKind(JsonNode graphError) {
        if (!graphError.isObject()) return null;
        JsonNode code = graphError.path("code");
        JsonNode transientFlag = graphError.path("is_transient");
        if (!(code.isMissingNode() || code.isNull() || code.isIntegralNumber() && code.canConvertToLong())
                || !(transientFlag.isMissingNode() || transientFlag.isNull() || transientFlag.isBoolean())) return null;
        long number = code.asLong();
        if (number == 4 || number == 17 || number == 32 || number == 341 || number == 613
                || number >= 80_000 && number <= 80_014) return FailureKind.RATE_LIMIT;
        return transientFlag.asBoolean(false) ? FailureKind.AVAILABILITY : null;
    }

    private static boolean reflectsToken(JsonNode node, String token) {
        if (node == null) return false;
        if (node.isTextual()) return node.textValue().contains(token);
        for (JsonNode child : node) {
            if (reflectsToken(child, token)) return true;
        }
        return false;
    }
}
