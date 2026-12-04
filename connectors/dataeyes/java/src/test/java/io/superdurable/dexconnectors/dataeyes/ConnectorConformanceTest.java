// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dataeyes;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/dataeyes/scenarios.json",
                "https://api.shuyanai.com",
                "dataeyes",
                "readWebPage",
                "test-secret",
                "readWebPage-missing-key",
                "readWebPage-oversize");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        DataEyesClient client =
                new DataEyesClient(credentials, "https://api.shuyanai.com", transport, limit);
        return client.readWebPage()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), ReadWebPageInput.class));
    }
}
