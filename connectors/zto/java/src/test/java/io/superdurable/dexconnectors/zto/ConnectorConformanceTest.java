// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zto;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.time.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/zto/scenarios.json",
                "https://japi.zto.com",
                "zto",
                "queryWaybillTrace",
                "app123",
                "queryWaybillTrace-defect",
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
        if (name.equals("queryWaybillTrace-oversized")) limit = 16;
        if (name.endsWith("-smallLimit")) limit = 16;
        ZTOClient client =
                new ZTOClient(
                        context ->
                                new Credentials(
                                        credentials.resolve(context).reveal(),
                                        new SecretString("secretKey")),
                        "https://japi.zto.com",
                        transport,
                        limit);
        return client.queryWaybillTrace()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), QueryWaybillTraceInput.class));
    }
}
