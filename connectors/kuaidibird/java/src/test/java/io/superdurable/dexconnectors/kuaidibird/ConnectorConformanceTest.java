// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidibird;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.time.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/kuaidibird/scenarios.json",
                "https://api.kdniao.com",
                "kuaidibird",
                "queryTracking",
                "1237100",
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
        KuaidiBirdClient client =
                new KuaidiBirdClient(
                        context ->
                                new Credentials(
                                        credentials.resolve(context),
                                        new SecretString("test-api-key")),
                        "https://api.kdniao.com",
                        transport,
                        limit);
        return client.queryTracking()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), QueryTrackingInput.class));
    }
}
