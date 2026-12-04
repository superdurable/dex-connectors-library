// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sto;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.time.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/sto/scenarios.json",
                "https://cloudinter-linkgateway.sto.cn",
                "sto",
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
        STOClient client =
                new STOClient(
                        context ->
                                new Credentials(
                                        credentials.resolve(context).reveal(),
                                        new SecretString("REDACTED_STO_APP_SECRET"),
                                        "resource123"),
                        "https://cloudinter-linkgateway.sto.cn/gateway/link.do",
                        transport,
                        limit);
        return client.queryWaybillTrace()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), QueryWaybillTraceInput.class));
    }
}
