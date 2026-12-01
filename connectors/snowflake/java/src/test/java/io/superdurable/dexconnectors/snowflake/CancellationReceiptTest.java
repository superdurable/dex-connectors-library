// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.snowflake;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Clock;

class CancellationReceiptTest {
    private static final String HANDLE = "00000000-0000-4000-8000-000000000003";
    private final Call call =
            Call.create(
                    CallId.of(HANDLE),
                    new ConnectionRef("snowflake", "test"),
                    new OperationRef("snowflake", "cancelStatement"),
                    null,
                    1);

    @Test
    void refusalRetainsOnlyValidProviderCodes() throws Exception {
        SnowflakeClient client =
                new SnowflakeClient(
                        "xy12345.us-east-2.aws.privatelink",
                        ignored ->
                                SnowflakeCredentials.programmaticAccessToken(
                                        new SecretString("test-secret")),
                        request -> {
                            assertTrue(
                                    request.getUrl()
                                            .startsWith(
                                                    "https://xy12345.us-east-2.aws.privatelink.snowflakecomputing.com/"));
                            return ProviderHttpResponse.buffered(
                                    422,
                                    null,
                                    "{\"code\":\"000709\",\"sqlState\":\"02000\",\"message\":\"test-secret\"}"
                                            .getBytes(StandardCharsets.UTF_8));
                        },
                        Clock.systemUTC());
        MutationAttempt<StatementCancellation> attempt =
                client.cancelStatement().invoke(call, new CancelStatementInput(HANDLE));
        assertEquals("providerRejected", attempt.getBranch());
        assertEquals("000709", attempt.getReceipt().getMetadata().get("code"));
        assertEquals("02000", attempt.getReceipt().getMetadata().get("sqlState"));
        assertEquals(HANDLE, attempt.getReceipt().getProviderObjectId());
        assertFalse(attempt.getFailure().getMessage().contains("test-secret"));
    }

    @Test
    void temporaryCredentialFailureRetriesBeforeDispatch() throws Exception {
        SnowflakeClient client =
                new SnowflakeClient(
                        "org-account",
                        ignored -> {
                            throw new IOException("synthetic");
                        },
                        request -> {
                            throw new AssertionError("unexpected HTTP call");
                        },
                        Clock.systemUTC());
        MutationAttempt<StatementCancellation> attempt =
                client.cancelStatement().invoke(call, new CancelStatementInput(HANDLE));
        assertEquals(MutationAttempt.Kind.RETRY, attempt.getKind());
        assertEquals(FailureKind.AVAILABILITY, attempt.getFailure().getKind());
    }
}
