// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidi100;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.time.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/kuaidi100/scenarios.json",
                "https://poll.kuaidi100.com",
                "kuaidi100",
                "queryTracking",
                "test-customer",
                "queryTracking-badCredentials",
                "queryTracking-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        Kuaidi100Client client =
                new Kuaidi100Client(
                        context ->
                                new Credentials(
                                        credentials.resolve(context), new SecretString("test-key")),
                        "https://poll.kuaidi100.com",
                        transport,
                        limit);
        return client.queryTracking()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), QueryTrackingInput.class));
    }
}
