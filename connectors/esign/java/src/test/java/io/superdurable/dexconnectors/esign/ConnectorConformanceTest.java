// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.esign;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/esign/scenarios.json",
                "https://openapi.esign.cn",
                "esign",
                "getSignFlowStatus",
                "test-secret",
                "getSignFlowStatus-missing-secret",
                "getSignFlowStatus-oversize");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        ESignClient client =
                new ESignClient(
                        c -> new ESignClient.Credentials("app-123", credentials.resolve(c)),
                        transport,
                        limit);
        return new GetSignFlowStatusQuery(
                        client,
                        java.time.Clock.fixed(
                                java.time.Instant.ofEpochMilli(1794830400000L),
                                java.time.ZoneOffset.UTC))
                .invoke(
                        call,
                        ESignClient.JSON.treeToValue(
                                scenario.required("input"), GetSignFlowStatusInput.class));
    }
}
