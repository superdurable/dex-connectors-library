// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.okki;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/okki/scenarios.json",
                "https://api-sandbox.xiaoman.cn",
                "okki",
                Collections.singleton("listCustomerFields"),
                "jwt123",
                "listCustomerFields-defect",
                "listCustomerFields-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        OkkiClient client =
                new OkkiClient(
                        attempt ->
                                new OkkiCredentials(
                                        "synthetic-client-id",
                                        new SecretString("secretKey"),
                                        credentials.resolve(attempt)),
                        "https://api-sandbox.xiaoman.cn",
                        transport,
                        scenario.path("name").asText().startsWith("listCustomerFields-oversized")
                                ? 16
                                : limit);
        return client.listCustomerFields().invoke(call, new ListCustomerFieldsInput());
    }
}
