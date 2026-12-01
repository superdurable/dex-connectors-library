// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.regex.Pattern;

final class CancelStatementOperation
        implements Mutation<CancelStatementInput, StatementCancellation> {
    private static final Pattern HANDLE =
            Pattern.compile("[a-fA-F0-9]{8}-(?:[a-fA-F0-9]{4}-){3}[a-fA-F0-9]{12}");
    private static final MutationDefinition DEFINITION =
            SnowflakeClient.definition("cancelStatement", MutationDefinition.class);
    private final SnowflakeClient client;

    CancelStatementOperation(SnowflakeClient client) {
        this.client = client;
    }

    public MutationDefinition definition() {
        return DEFINITION;
    }

    public String idempotencyKey(CallId id, CancelStatementInput input) {
        return id.value();
    }

    public MutationAttempt<StatementCancellation> invoke(Call call, CancelStatementInput input)
            throws InterruptedException {
        if (input == null || !HANDLE.matcher(input.statementHandle).matches())
            return failed(
                    "defect",
                    FailureKind.VALIDATION,
                    "statementHandle must be the UUID-shaped handle submitStatement returned",
                    Receipt.empty());
        String path =
                "/api/v2/statements/"
                        + input.statementHandle
                        + "/cancel?requestId="
                        + call.getIdempotencyKey();
        try (ProviderHttpResponse response =
                client.send(call, "POST", path, "{}".getBytes(StandardCharsets.US_ASCII))) {
            int status = response.getStatusCode();
            boolean complete = true;
            JsonNode document = null;
            try {
                byte[] body = response.readBoundedBody(1 << 20);
                try {
                    document = SnowflakeClient.JSON.readTree(body);
                } catch (IOException malformed) {
                    document = null;
                }
            } catch (IOException | BodyTooLargeException truncated) {
                complete = false;
            }
            String code = code(document, "code", "[0-9]{6}"),
                    state = code(document, "sqlState", "[0-9A-Z]{5}");
            Receipt.Builder receipt =
                    Receipt.newBuilder()
                            .callId(call.getId())
                            .idempotencyKey(call.getIdempotencyKey())
                            .observedAt(Rfc3339NanoTimestamp.fromInstant(client.clock.instant()))
                            .provider("snowflake")
                            .providerObjectId(input.statementHandle);
            if (!code.isEmpty()) receipt.putMetadata("code", code);
            if (!state.isEmpty()) receipt.putMetadata("sqlState", state);
            if (status == 200
                    || (status == 422
                            && complete
                            && !"000709".equals(code)
                            && call.getContext() != null
                            && call.getContext().getAttempt() > 1))
                return MutationAttempt.branch(
                        "canceled",
                        new StatementCancellation(input.statementHandle),
                        receipt.build());
            String message =
                    "Snowflake returned HTTP "
                            + status
                            + (code.isEmpty() ? "" : " with code " + code)
                            + (state.isEmpty() ? "" : " and SQLSTATE " + state);
            if (status == 408 || code.equals("000604"))
                message += "; the statement exceeded statementTimeoutSeconds or was canceled";
            else if (status >= 300 && status < 400)
                message += "; the connector never follows redirects, so check accountIdentifier";
            if (status == 429 || status == 500 || status == 502 || status == 503 || status == 504)
                return MutationAttempt.retry(
                        failure(
                                status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                                message),
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"),
                                client.clock.instant()));
            if (complete) {
                FailureKind kind = refusal(status, code, state);
                if (kind != null) return failed("providerRejected", kind, message, receipt.build());
            }
            return MutationAttempt.retry(failure(FailureKind.AVAILABILITY, message), Duration.ZERO);
        } catch (SnowflakeClient.CredentialUnavailableException error) {
            return MutationAttempt.retry(
                    failure(
                            FailureKind.AVAILABILITY,
                            "Snowflake credentials are temporarily unavailable"),
                    Duration.ZERO);
        } catch (SnowflakeClient.InvalidCredentialException invalid) {
            return failed(
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "Snowflake connection credentials are invalid",
                    Receipt.empty());
        } catch (AddressRefusalException refused) {
            return MutationAttempt.retry(
                    failure(
                            FailureKind.TRANSPORT,
                            "the Snowflake SQL API request failed or its response could not be"
                                + " read"),
                    Duration.ZERO);
        } catch (IOException unavailable) {
            return MutationAttempt.retry(
                    failure(
                            FailureKind.TRANSPORT,
                            "the Snowflake SQL API request failed or its response could not be"
                                    + " read"),
                    Duration.ZERO);
        }
    }

    private static String code(JsonNode document, String field, String pattern) {
        if (document == null || !document.path(field).isTextual()) return "";
        String value = document.get(field).textValue();
        return value.matches(pattern) ? value : "";
    }

    private static FailureKind refusal(int status, String code, String state) {
        switch (status) {
            case 400:
                return FailureKind.VALIDATION;
            case 401:
                return FailureKind.AUTHENTICATION;
            case 403:
                return FailureKind.AUTHORIZATION;
            case 404:
                return FailureKind.NOT_FOUND;
            case 411:
            case 413:
            case 414:
            case 415:
                return FailureKind.PROVIDER_REJECTION;
            case 422:
                if (code.equals("000709") || state.equals("02000")) return FailureKind.NOT_FOUND;
                if (code.equals("000604") || state.equals("57014")) return FailureKind.AVAILABILITY;
                if (state.startsWith("28")) return FailureKind.AUTHENTICATION;
                if (state.equals("42501")) return FailureKind.AUTHORIZATION;
                if (state.startsWith("23")) return FailureKind.CONFLICT;
                if (state.startsWith("22") || state.startsWith("42") || state.startsWith("07"))
                    return FailureKind.VALIDATION;
                return FailureKind.PROVIDER_REJECTION;
            default:
                return null;
        }
    }

    private static Failure failure(FailureKind kind, String message) {
        return new Failure(kind, "snowflake", "cancelStatement", message);
    }

    private static MutationAttempt<StatementCancellation> failed(
            String branch, FailureKind kind, String message, Receipt receipt) {
        return MutationAttempt.branch(
                branch, new StatementCancellation(""), receipt, failure(kind, message));
    }
}
