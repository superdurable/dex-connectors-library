// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cainiao;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.time.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/cainiao/scenarios.json",
                "https://eco.taobao.com",
                "cainiao",
                "queryWaybillTrace",
                "123456",
                "queryWaybillTrace-missing-credentials",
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
        if (name.equals("queryWaybillTrace-oversized")) limit = 8;
        if (name.endsWith("-smallLimit")) limit = 16;
        CainiaoClient client =
                new CainiaoClient(
                        context ->
                                new Credentials(
                                        credentials.resolve(context).reveal(),
                                        new SecretString("secretKey"),
                                        new SecretString("sessionToken")),
                        "https://eco.taobao.com/router/rest",
                        transport,
                        limit,
                        Clock.fixed(Instant.parse("2026-10-22T07:26:40Z"), ZoneOffset.UTC));
        return client.queryWaybillTrace()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), QueryWaybillTraceInput.class));
    }
}
