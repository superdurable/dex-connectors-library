// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.snowflake;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.Test;

import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.util.Collections;
import java.util.zip.GZIPOutputStream;

class SubmissionReceiptTest {
    private static final String HANDLE = "00000000-0000-4000-8000-000000000003";
    private final Call call =
            Call.create(
                    CallId.of(HANDLE),
                    new ConnectionRef("snowflake", "test"),
                    new OperationRef("snowflake", "submitStatement"),
                    null,
                    1);
    private final SubmitStatementOperation operation =
            new SubmitStatementOperation(
                    new SnowflakeClient(
                            "org-account",
                            ignored -> {
                                throw new AssertionError();
                            },
                            request -> {
                                throw new AssertionError();
                            },
                            Clock.systemUTC()));

    @Test
    void compressedPartitionProducesOnlyTheHandleAndTime() throws Exception {
        String body =
                "{\"data\":[[\"unretained"
                    + " row\"]],\"createdOn\":1767225600123,\"statementHandle\":\""
                        + HANDLE
                        + "\"}";
        ByteArrayOutputStream encoded = new ByteArrayOutputStream();
        try (GZIPOutputStream gzip = new GZIPOutputStream(encoded)) {
            gzip.write(body.getBytes(StandardCharsets.UTF_8));
        }
        ProviderHttpHeaders headers =
                new ProviderHttpHeaders(
                        Collections.singletonMap(
                                "Content-Encoding", Collections.singletonList("gzip")));
        try (ProviderHttpResponse response =
                ProviderHttpResponse.buffered(200, headers, encoded.toByteArray())) {
            MutationAttempt<StatementSubmission> result = operation.classify(call, response, null);
            assertEquals("submitted", result.getBranch());
            assertEquals("2026-01-01T00:00:00.123Z", result.getValue().submittedAt);
            assertEquals(HANDLE, result.getReceipt().getProviderObjectId());
        }
    }

    @Test
    void malformedAcknowledgmentRetriesInsteadOfRepeatingWithANewIdentity() throws Exception {
        for (String body :
                new String[] {
                    "{}",
                    "{\"statementHandle\":\"invalid\"}",
                    "{\"statementHandle\":\"" + HANDLE + "\"}[]",
                    "{\"statementHandle\":\"" + HANDLE + "\",\"data\":{}}"
                }) {
            try (ProviderHttpResponse response =
                    ProviderHttpResponse.buffered(
                            202, null, body.getBytes(StandardCharsets.UTF_8))) {
                MutationAttempt<StatementSubmission> result =
                        operation.classify(call, response, null);
                assertEquals(MutationAttempt.Kind.RETRY, result.getKind());
                assertEquals(FailureKind.PROTOCOL, result.getFailure().getKind());
            }
        }
    }
}
