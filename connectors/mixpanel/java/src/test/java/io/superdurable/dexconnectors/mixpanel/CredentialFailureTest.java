// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.Test;

import java.io.IOException;

class CredentialFailureTest {
    private static final Call CALL =
            Call.create(
                    CallId.of("388bc80a-92a6-58f1-a542-b505391c071d"),
                    new ConnectionRef("mixpanel", "mixpanel"),
                    new OperationRef("mixpanel", "queryProfiles"),
                    null,
                    1);

    private static QueryAttempt<QueriedProfiles> resolve(
            CredentialProvider<MixpanelClient.Credentials> credentials) throws Exception {
        MixpanelClient client =
                new MixpanelClient(
                        new MixpanelClient.Config(42),
                        credentials,
                        request -> {
                            throw new AssertionError("unexpected provider request");
                        });
        return client.queryProfiles().invoke(CALL, new QueryProfilesInput("member"));
    }

    @Test
    void retriesTransientErrorsBeforeDispatch() throws Exception {
        QueryAttempt<?> missing =
                resolve(
                        call -> {
                            throw new IllegalArgumentException("connection is not configured");
                        });
        assertTrue(missing.isRetry());
        assertEquals(FailureKind.AVAILABILITY, missing.getFailure().getKind());
        assertTrue(
                resolve(
                                call -> {
                                    throw new IOException("store unavailable");
                                })
                        .isRetry());
    }

    @Test
    void selectsDefectForTerminalCredentialsBeforeDispatch() throws Exception {
        for (RuntimeException error :
                new RuntimeException[] {
                    new ReauthorizationRequiredException(),
                    new ConnectionNotSelectedException(),
                    new CredentialBrokerRejectedException("denied")
                }) {
            QueryAttempt<?> attempt =
                    resolve(
                            call -> {
                                throw error;
                            });
            assertEquals("defect", attempt.getBranch());
            assertEquals(FailureKind.AUTHENTICATION, attempt.getFailure().getKind());
        }
        assertEquals(
                "defect",
                resolve(
                                call -> {
                                    throw new ObjectNotFoundException("missing");
                                })
                        .getBranch());
        assertEquals(
                "defect",
                resolve(
                                call ->
                                        new MixpanelClient.Credentials(
                                                new SecretString("user"), new SecretString("")))
                        .getBranch());
    }
}
