// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.Duration;
import java.util.*;

final class GetStatementResultOperation implements Query<GetStatementResultInput, StatementResult> {
    private static final String OPERATION = "getStatementResult";
    private static final QueryDefinition DEFINITION =
            SnowflakeClient.definition(OPERATION, QueryDefinition.class);
    private final SnowflakeClient client;

    GetStatementResultOperation(SnowflakeClient client) {
        this.client = client;
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<StatementResult> invoke(Call call, GetStatementResultInput input)
            throws InterruptedException {
        if (input == null
                || !StatementMutation.HANDLE.matcher(input.statementHandle).matches()
                || input.partition < 0
                || input.partition > 0 && (input.columns.isEmpty() || !unique(input.columns)))
            return failed(
                    "defect",
                    empty("", 0, null),
                    Receipt.empty(),
                    FailureKind.VALIDATION,
                    "Invalid statement handle, partition, or later partition columns");
        String path =
                "/api/v2/statements/"
                        + input.statementHandle
                        + (input.partition == 0 ? "" : "?partition=" + input.partition);
        try (ProviderHttpResponse response = client.send(call, "GET", path, null)) {
            if (response.getStatusCode() == 200) return completed(call, input, response);
            return status(call, input, response);
        } catch (SnowflakeClient.InvalidCredentialException invalid) {
            return failed(
                    "defect",
                    empty(input.statementHandle, input.partition, null),
                    Receipt.empty(),
                    FailureKind.AUTHENTICATION,
                    "Snowflake connection credentials are invalid");
        } catch (SnowflakeClient.CredentialUnavailableException unavailable) {
            return retry(
                    FailureKind.AVAILABILITY,
                    "Snowflake credentials are temporarily unavailable",
                    Duration.ZERO);
        } catch (IOException | AddressRefusalException transport) {
            return retry(
                    FailureKind.TRANSPORT,
                    "the Snowflake SQL API request failed or its response could not be read",
                    Duration.ZERO);
        }
    }

    private QueryAttempt<StatementResult> completed(
            Call call, GetStatementResultInput input, ProviderHttpResponse response)
            throws IOException {
        StatementResult empty = empty(input.statementHandle, input.partition, null);
        Receipt receipt = receipt(call, input, null);
        try {
            ResultPartition result =
                    ResultPartition.read(response, client.maxRows, client.maxResponseBytes);
            receipt = receipt(call, input, result.status);
            List<Column> columns = input.partition == 0 ? result.columns() : input.columns;
            if (!unique(columns))
                return failed(
                        "defect",
                        empty,
                        receipt,
                        FailureKind.VALIDATION,
                        "Use unique result column aliases");
            StatementResult value = result.convert(input, columns, client.maxResponseBytes);
            if (value.truncated)
                return failed(
                        "truncated",
                        value,
                        receipt,
                        FailureKind.RESPONSE_TOO_LARGE,
                        "The partition exceeded the configured row or byte limit");
            return QueryAttempt.branch("completed", value, receipt);
        } catch (BodyTooLargeException | ResultPartition.Oversized invalid) {
            return failed(
                    "invalidResponse",
                    empty,
                    receipt,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Snowflake response exceeded the body limit");
        } catch (ProviderTransportException transport) {
            throw transport;
        } catch (IOException | IllegalArgumentException invalid) {
            return failed(
                    "invalidResponse",
                    empty,
                    receipt,
                    FailureKind.PROTOCOL,
                    "Snowflake returned invalid partition data");
        }
    }

    private QueryAttempt<StatementResult> status(
            Call call, GetStatementResultInput input, ProviderHttpResponse response) {
        int status = response.getStatusCode();
        JsonNode document = null;
        try {
            document = SnowflakeClient.JSON.readTree(response.readPrefix(64 << 10));
        } catch (IOException invalid) {
            // Status classification still applies when error details are unavailable.
        }
        Receipt receipt = receipt(call, input, document);
        StatementResult empty =
                empty(
                        input.statementHandle,
                        input.partition,
                        status == 202 ? ResultPartition.submittedAt(document) : null);
        if (status == 202) return QueryAttempt.branch("running", empty, receipt);
        String code = receipt.getMetadata().getOrDefault("code", "");
        String state = receipt.getMetadata().getOrDefault("sqlState", "");
        String message = "Snowflake returned HTTP " + status;
        if (status == 429 || status == 500 || status == 502 || status == 503 || status == 504)
            return retry(
                    status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                    message,
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), client.clock.instant()));
        FailureKind kind = StatementMutation.refusal(status, code, state);
        if (status == 408) kind = FailureKind.AVAILABILITY;
        if (status >= 300 && status < 400) kind = FailureKind.PROTOCOL;
        return failed(
                "providerRejected",
                empty,
                receipt,
                kind == null ? FailureKind.PROVIDER_REJECTION : kind,
                message);
    }

    private Receipt receipt(Call call, GetStatementResultInput input, JsonNode document) {
        Receipt.Builder result =
                Receipt.newBuilder()
                        .callId(call.getId())
                        .provider("snowflake")
                        .observedAt(Rfc3339NanoTimestamp.fromInstant(client.clock.instant()))
                        .providerObjectId(input.statementHandle);
        String code = StatementMutation.code(document, "code", "[0-9]{6}");
        String state = StatementMutation.code(document, "sqlState", "[0-9A-Z]{5}");
        if (!code.isEmpty()) result.putMetadata("code", code);
        if (!state.isEmpty()) result.putMetadata("sqlState", state);
        return result.build();
    }

    private static boolean unique(List<Column> columns) {
        Set<String> names = new HashSet<>();
        return columns.stream().allMatch(column -> column != null && names.add(column.name));
    }

    private static StatementResult empty(String handle, int partition, String time) {
        return new StatementResult(handle, null, null, partition, 0, null, false, null, time);
    }

    private static QueryAttempt<StatementResult> retry(
            FailureKind kind, String message, Duration duration) {
        return QueryAttempt.retry(new Failure(kind, "snowflake", OPERATION, message), duration);
    }

    private static QueryAttempt<StatementResult> failed(
            String branch,
            StatementResult value,
            Receipt receipt,
            FailureKind kind,
            String message) {
        return QueryAttempt.branch(
                branch, value, receipt, new Failure(kind, "snowflake", OPERATION, message));
    }
}
