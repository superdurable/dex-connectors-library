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
import java.util.Arrays;
import java.util.HashSet;
import java.util.Set;

final class ConnectorConformanceTest extends QueryScenarios {
    static final String FIXTURE = "../../../conformance/connectors/notion/scenarios.json";

    private static final Set<String> OPERATIONS = new HashSet<>(Arrays.asList("search", "getPage", "queryDatabase"));

    ConnectorConformanceTest() {
        super(FIXTURE, "https://api.notion.com/v1", NotionClient.ID, OPERATIONS,
                "ntn_test_token_value", "", "");
    }

    @Override
    protected boolean includesOperation(String operation) {
        return OPERATIONS.contains(operation);
    }

    @Override
    protected QueryAttempt<?> invokeScenario(Call call, JsonNode scenario, CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport, int limit) throws Exception {
        NotionClient client = new NotionClient(new NotionConfig(null), credentials, transport,
                () -> Instant.parse("2026-01-02T03:04:05Z"));
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "search": return client.search().invoke(call, NotionClient.JSON.treeToValue(input, SearchInput.class));
            case "queryDatabase": return client.queryDatabase().invoke(call, NotionClient.JSON.treeToValue(input, QueryDatabaseInput.class));
            case "getPage": return client.getPage().invoke(call, NotionClient.JSON.treeToValue(input, GetPageInput.class));
            default: throw new IllegalArgumentException("Unknown Notion Query");
        }
    }
}
