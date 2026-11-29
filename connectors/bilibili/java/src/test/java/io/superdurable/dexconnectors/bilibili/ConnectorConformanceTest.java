// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bilibili;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/bilibili/scenarios.json",
                "https://member.bilibili.com",
                "bilibili",
                "getAuthorizedUser",
                "token789",
                "getAuthorizedUser-defect",
                "getAuthorizedUser-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        if (scenario.path("name").asText().endsWith("-smallLimit")) limit = 16;
        AccountIdentity.GetAuthorizedUserOperation operation =
                new AccountIdentity.GetAuthorizedUserOperation(
                        "https://member.bilibili.com",
                        callContext ->
                                new AccountIdentity.Credentials(
                                        "client123",
                                        new SecretString("secret456"),
                                        credentials.resolve(callContext)),
                        transport,
                        limit,
                        () -> new byte[16],
                        () -> 1730185575L);
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(
                                scenario.get("input"),
                                AccountIdentity.GetAuthorizedUserInput.class));
    }

    @org.junit.jupiter.api.Test
    void rejectsInvalidEndpointBeforeDispatch() {
        for (String endpoint :
                java.util.Arrays.asList(
                        "https://member.bilibili.com/x",
                        "https://member.bilibili.com/x/../",
                        "https://user@member.bilibili.com",
                        "https://member.bilibili.com?secret=test")) {
            org.junit.jupiter.api.Assertions.assertThrows(
                    IllegalArgumentException.class,
                    () ->
                            new AccountIdentity.GetAuthorizedUserOperation(
                                    endpoint,
                                    call -> null,
                                    request -> {
                                        throw new AssertionError("unexpected dispatch");
                                    },
                                    32768));
        }
    }
}
