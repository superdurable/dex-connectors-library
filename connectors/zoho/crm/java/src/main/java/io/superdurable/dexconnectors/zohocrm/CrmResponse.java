// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.regex.Pattern;
import java.util.Collections;
import java.util.List;

final class CrmResponse {
    private static final Pattern ERROR_CODE = Pattern.compile("[A-Z][A-Z0-9_]{0,63}");
    private static final Pattern CREDIT_COUNT = Pattern.compile("[0-9]{1,12}");
    final int status;
    final byte[] body;
    final ProviderHttpHeaders headers;
    final String failureBranch;
    final FailureKind failure;
    final Duration retryAfter;
    final ErrorSummary error;

    CrmResponse(int status, ProviderHttpHeaders headers, byte[] body) {
        this(status, headers, body, status >= 300 ? describeError(body) : null);
    }

    private CrmResponse(int status, ProviderHttpHeaders headers, byte[] body, ErrorSummary rejected) {
        this.status = status;
        this.headers = headers;
        this.body = body;
        this.error = rejected == null ? ErrorSummary.EMPTY : rejected;
        this.retryAfter = ProviderHttp.parseRetryAfter(headers.first("Retry-After"), Instant.now());
        this.failure = rejected == null ? null : classify(status, rejected);
        this.failureBranch = isRetryableStatus(status) ? "" : "providerRejected";
    }

    private CrmResponse(String branch, FailureKind failure) {
        this.status = 0;
        this.headers = ProviderHttpHeaders.EMPTY;
        this.body = new byte[0];
        this.failureBranch = branch;
        this.failure = failure;
        this.retryAfter = Duration.ZERO;
        this.error = ErrorSummary.EMPTY;
    }

    static CrmResponse failed(String branch, FailureKind kind) {
        return new CrmResponse(branch, kind);
    }

    CrmResponse withWriteError() {
        if (failure != null) return this;
        try {
            JsonNode document = RecordResults.JSON.readTree(body);
            JsonNode data = document == null ? null : document.path("data");
            if (data != null && data.isArray() && data.size() == 1
                    && "error".equals(data.get(0).path("status").textValue())) {
                return new CrmResponse(status, headers, body, ErrorSummary.from(data.get(0)));
            }
        } catch (IOException malformed) {
            // The write decoder will treat the outcome as unconfirmed.
            return this;
        }
        return this;
    }

    Receipt receipt(Call call, String recordId) {
        if (status == 0) return Receipt.empty();
        Receipt.Builder receipt = Receipt.newBuilder().callId(call.getId()).provider(ZohoCrmClient.CONNECTOR_ID)
                .idempotencyKey(call.getIdempotencyKey()).providerObjectId(recordId)
                .observedAt(Rfc3339NanoTimestamp.fromInstant(Instant.now()));
        String credits = headers.first("X-API-CREDITS-REMAINING");
        if (credits != null && CREDIT_COUNT.matcher(credits).matches()) receipt.putMetadata("remainingCredits", credits);
        return receipt.build();
    }

    static boolean containsCredential(byte[] body, String token) {
        if (new String(body, StandardCharsets.UTF_8).contains(token)) return true;
        try {
            return reflectsToken(RecordResults.JSON.readTree(body), token);
        } catch (IOException malformed) {
            return false;
        }
    }

    private static boolean reflectsToken(JsonNode value, String token) {
        if (value == null) return false;
        if (value.isTextual()) return value.textValue().contains(token);
        for (JsonNode child : value) {
            if (reflectsToken(child, token)) return true;
        }
        return false;
    }

    private static boolean isRetryableStatus(int status) {
        return status == 429 || status == 408 || status >= 500;
    }

    private static FailureKind classify(int status, ErrorSummary error) {
        if (status == 429) return FailureKind.RATE_LIMIT;
        if (status == 408 || status >= 500) return FailureKind.AVAILABILITY;
        if (status >= 300 && status < 400) return FailureKind.PROTOCOL;
        if ("OAUTH_SCOPE_MISMATCH".equals(error.code)) return FailureKind.AUTHORIZATION;
        if (status == 401) return FailureKind.AUTHENTICATION;
        if (status == 403 || "NO_PERMISSION".equals(error.code) || "AUTHORIZATION_FAILED".equals(error.code))
            return FailureKind.AUTHORIZATION;
        if ("DUPLICATE_DATA".equals(error.code)) return FailureKind.CONFLICT;
        if (status == 404 || error.isInvalidRecordId()) return FailureKind.NOT_FOUND;
        if (status == 400 || status == 422 || status >= 200 && status < 300) return FailureKind.VALIDATION;
        return FailureKind.PROVIDER_REJECTION;
    }

    private static ErrorSummary describeError(byte[] body) {
        try {
            JsonNode document = RecordResults.JSON.readTree(body);
            if (document == null || !document.isObject()) return ErrorSummary.EMPTY;
            ErrorSummary requestError = ErrorSummary.from(document);
            if (!requestError.code.isEmpty()) return requestError;
            for (JsonNode row : document.path("data")) {
                if ("error".equals(row.path("status").textValue())) return ErrorSummary.from(row);
            }
            return ErrorSummary.EMPTY;
        } catch (IOException malformed) {
            return ErrorSummary.EMPTY;
        }
    }

    static final class ErrorSummary {
        private static final ErrorSummary EMPTY = new ErrorSummary("", "", "", false);
        final String code;
        private final String field;
        private final String duplicateRecordId;
        private final boolean hasId;

        private ErrorSummary(String code, String field, String duplicateRecordId, boolean hasId) {
            this.code = code;
            this.field = field;
            this.duplicateRecordId = duplicateRecordId;
            this.hasId = hasId;
        }

        private static ErrorSummary from(JsonNode error) {
            String code = error.path("code").asText("");
            if (!ERROR_CODE.matcher(code).matches()) return EMPTY;
            JsonNode detail = error.path("details");
            String field = detail.path("api_name").asText("");
            JsonNode id = detail.path("id");
            String duplicate = detail.path("duplicate_record").path("id").textValue();
            return new ErrorSummary(code, CoqlQueries.isFieldPath(field) ? field : "",
                    CoqlQueries.isRecordId(duplicate) ? duplicate : "", !id.isMissingNode() && !id.isNull());
        }

        List<ProviderError> providerErrors() {
            return code.isEmpty() ? Collections.emptyList()
                    : Collections.singletonList(new ProviderError(code, field, duplicateRecordId));
        }

        boolean isInvalidRecordId() {
            return "INVALID_DATA".equals(code) && ("id".equals(field) || field.isEmpty() && hasId);
        }
    }
}
