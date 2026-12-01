// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import java.time.Instant;
import java.util.Collections;

final class ConnectorConformanceTest extends QueryScenarios {
    static final String FIXTURE = "../../../conformance/connectors/notion/scenarios.json";

    ConnectorConformanceTest() {
        super(FIXTURE, "https://api.notion.com/v1", NotionClient.ID, Collections.singleton("search"),
                "ntn_test_token_value", "", "");
    }

    @Override
    protected boolean includesOperation(String operation) {
        return "search".equals(operation);
    }

    @Override
    protected QueryAttempt<?> invokeScenario(Call call, JsonNode scenario, CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport, int limit) throws Exception {
        NotionClient client = new NotionClient(new NotionConfig(null), credentials, transport,
                () -> Instant.parse("2026-01-02T03:04:05Z"));
        return client.search().invoke(call, NotionClient.JSON.treeToValue(scenario.required("input"), SearchInput.class));
    }
}
