// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jdlogistics;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.time.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/jdlogistics/scenarios.json",
                "https://api.jdl.com",
                "jdlogistics",
                "queryWaybillTrace",
                "app123",
                "",
                "queryWaybillTrace-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        String name = scenario.path("name").asText();
        if (name.equals("queryWaybillTrace-oversized")) limit = 5;
        if (name.endsWith("-smallLimit")) limit = 16;
        JDLogisticsClient client =
                new JDLogisticsClient(
                        context ->
                                new Credentials(
                                        credentials.resolve(context).reveal(),
                                        new SecretString("secretKey"),
                                        new SecretString("token123"),
                                        "010K123"),
                        "https://api.jdl.com",
                        transport,
                        limit,
                        Clock.fixed(Instant.parse("2025-01-01T19:04:05Z"), ZoneOffset.UTC));
        return client.queryWaybillTrace()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), QueryWaybillTraceInput.class));
    }
}
