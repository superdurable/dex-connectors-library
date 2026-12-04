// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.providerhttp.BodyTooLargeException;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.Arrays;
import java.util.Iterator;
import java.util.Map;
import java.util.regex.Pattern;

final class GraphResponse {
    enum Outcome { SUCCESS, RETRY, AMBIGUOUS, REJECTED, INVALID, MISSING_ITEM, DEFECT }

    private static final byte[] EMPTY = new byte[0];
    private static final Pattern REQUEST_ID = Pattern.compile("[A-Za-z0-9-]{1,64}");
    final Outcome outcome;
    final FailureKind failure;
    final int status;
    final byte[] body;
    final Duration retryAfter;
    private final String requestId;

    private GraphResponse(Outcome outcome, FailureKind failure, int status, byte[] body,
            Duration retryAfter, String requestId) {
        this.outcome = outcome;
        this.failure = failure;
        this.status = status;
        this.body = body;
        this.retryAfter = retryAfter;
        this.requestId = requestId;
    }

    static GraphResponse classify(ProviderHttpResponse response, long limit, String token, Instant now) {
        int status = response.getStatusCode();
        String id = response.getHeaders().first("request-id");
        String requestId = id != null && REQUEST_ID.matcher(id).matches() && !id.contains(token) ? id : "";
        if (status >= 200 && status < 300) {
            try {
                byte[] body = response.readBoundedBody(limit);
                if (containsToken(body, token)) {
                    return failure(Outcome.INVALID, FailureKind.PROTOCOL, status, Duration.ZERO, requestId);
                }
                return new GraphResponse(Outcome.SUCCESS, null, status, body, Duration.ZERO, requestId);
            } catch (BodyTooLargeException oversized) {
                return failure(Outcome.INVALID, FailureKind.RESPONSE_TOO_LARGE, status, Duration.ZERO, requestId);
            } catch (IOException unavailable) {
                return failure(Outcome.AMBIGUOUS, FailureKind.TRANSPORT, status, Duration.ZERO, requestId);
            }
        }
        String code = errorCode(response, token);
        Duration delay = ProviderHttp.parseRetryAfter(response.getHeaders().first("Retry-After"), now);
        if (status == 429 || status == 509) return failure(Outcome.RETRY, FailureKind.RATE_LIMIT, status, delay, requestId);
        if (status == 408) return failure(Outcome.RETRY, FailureKind.AVAILABILITY, status, delay, requestId);
        if (status == 409 || status == 423) return failure(Outcome.RETRY, FailureKind.CONFLICT, status, delay, requestId);
        if (status == 501) return failure(Outcome.REJECTED, FailureKind.PROVIDER_REJECTION, status, delay, requestId);
        if (status == 507 || status == 403 && code.contains("Quota"))
            return failure(Outcome.REJECTED, FailureKind.QUOTA_EXHAUSTED, status, delay, requestId);
        if (status >= 500) return failure(Outcome.AMBIGUOUS, FailureKind.AVAILABILITY, status, delay, requestId);
        if (status == 401) return failure(Outcome.REJECTED, FailureKind.AUTHENTICATION, status, delay, requestId);
        if (status == 403) return failure(Outcome.REJECTED, FailureKind.AUTHORIZATION, status, delay, requestId);
        if (status == 404 && (code.isEmpty() || "ErrorItemNotFound".equals(code))
                || status == 400 && "ErrorInvalidIdMalformed".equals(code)) {
            return failure(Outcome.MISSING_ITEM, FailureKind.NOT_FOUND, status, delay, requestId);
        }
        if (status == 404) return failure(Outcome.REJECTED, FailureKind.NOT_FOUND, status, delay, requestId);
        if (status >= 300 && status < 400)
            return failure(Outcome.REJECTED, FailureKind.PROTOCOL, status, delay, requestId);
        if (status == 400 || status == 422 || status == 413)
            return failure(Outcome.REJECTED, FailureKind.VALIDATION, status, delay, requestId);
        return failure(Outcome.REJECTED, FailureKind.PROVIDER_REJECTION, status, delay, requestId);
    }

    static GraphResponse failure(Outcome outcome, FailureKind kind) {
        return failure(outcome, kind, 0, Duration.ZERO, "");
    }

    static GraphResponse failure(Outcome outcome, FailureKind kind, int status, Duration delay, String requestId) {
        return new GraphResponse(outcome, kind, status, EMPTY, delay, requestId);
    }

    Receipt receipt(Call call, String objectId, Instant now) {
        return status == 0 ? Receipt.empty() : new Receipt(call.getId(), OutlookMailClient.GRAPH_PROVIDER,
                Rfc3339NanoTimestamp.fromInstant(now), call.getIdempotencyKey(), objectId, requestId, null);
    }

    private static String errorCode(ProviderHttpResponse response, String token) {
        try {
            byte[] body = response.readPrefix(ProviderHttp.MAX_ERROR_BODY_BYTES);
            for (String value : ProviderHttp.readErrorTokens(body, Arrays.asList("/error/code", "/error/innerError/code"))) {
                if (!value.contains(token)) return value;
            }
        } catch (IOException unreadable) {
            return "";
        }
        return "";
    }

    private static boolean containsToken(byte[] body, String token) {
        if (new String(body, StandardCharsets.UTF_8).contains(token)) return true;
        try {
            JsonNode document = MessageResults.JSON.readTree(body);
            return document != null && hasReflectedToken(document, token);
        } catch (IOException malformed) {
            return false;
        }
    }

    private static boolean hasReflectedToken(JsonNode node, String token) {
        if (node.isTextual()) return node.textValue().contains(token);
        if (node.isArray()) {
            for (JsonNode value : node) if (hasReflectedToken(value, token)) return true;
        } else if (node.isObject()) {
            Iterator<Map.Entry<String, JsonNode>> fields = node.fields();
            while (fields.hasNext()) {
                Map.Entry<String, JsonNode> field = fields.next();
                if (field.getKey().contains(token) || hasReflectedToken(field.getValue(), token)) return true;
            }
        }
        return false;
    }
}
