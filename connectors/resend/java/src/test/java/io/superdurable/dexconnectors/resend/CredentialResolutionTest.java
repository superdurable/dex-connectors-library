// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.resend.ResendModels.GetDomainInput;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.Test;

import java.io.IOException;

class CredentialResolutionTest {
    private static QueryAttempt<?> attempt(CredentialProvider<SecretString> keys) throws Exception {
        ResendClient client =
                new ResendClient(
                        "https://api.resend.com",
                        keys,
                        request -> {
                            throw new AssertionError("dispatched with unavailable credentials");
                        },
                        256);
        Call call =
                Call.create(
                        CallId.of("24a8b425-1d06-4ee9-95d9-020cbaec0f7b"),
                        new ConnectionRef("resend", "resend"),
                        new OperationRef("resend", "getDomain"),
                        null,
                        1);
        return client.getDomain().invoke(call, new GetDomainInput("sample"));
    }

    @Test
    void temporaryStoreFailureRetriesWithoutDispatch() throws Exception {
        QueryAttempt<?> attempt =
                attempt(call -> {
                    throw new IOException("temporary store failure");
                });
        assertTrue(attempt.isRetry());
        assertEquals(FailureKind.AVAILABILITY, attempt.getFailure().getKind());
    }

    @Test
    void rejectedAndInvalidKeysSelectDefectWithoutDispatch() throws Exception {
        for (CredentialProvider<SecretString> keys :
                java.util.Arrays.<CredentialProvider<SecretString>>asList(
                        call -> new SecretString("bad\nheader"),
                        call -> {
                            throw new IOException("wrapped", new ConnectionNotSelectedException());
                        })) {
            QueryAttempt<?> attempt = attempt(keys);
            assertEquals("defect", attempt.getBranch());
            assertEquals(FailureKind.AUTHENTICATION, attempt.getFailure().getKind());
        }
    }
}
