// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.suxin;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/suxin/scenarios.json",
                "https://pc.suxin365.com",
                "suxin",
                "listOrganizations",
                "app_test_123",
                "listOrganizations-defect",
                "");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        SuxinClient client =
                new SuxinClient(
                        c ->
                                new SuxinClient.Credentials(
                                        credentials.resolve(c), new SecretString("sk_test_123")),
                        transport,
                        limit);
        return client.listOrganizations()
                .invoke(
                        call,
                        SuxinClient.JSON.treeToValue(
                                scenario.required("input"), ListOrganizationsInput.class));
    }
}
