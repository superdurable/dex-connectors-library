// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zoomeye;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../../conformance/connectors/knownsec/zoomeye/scenarios.json",
                "https://api.zoomeye.ai",
                "zoomeye",
                "getAccountQuota",
                "test-zoomeye-api-key",
                "getAccountQuota-defect",
                "getAccountQuota-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        if (scenario.path("name").asText().endsWith("-smallLimit")) limit = 16;
        AccountQuota.GetAccountQuotaOperation operation =
                new AccountQuota.GetAccountQuotaOperation(credentials, transport, limit);
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(
                                scenario.get("input"), AccountQuota.GetAccountQuotaInput.class));
    }
}
