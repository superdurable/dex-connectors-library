// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Set;

class ConnectorConformanceTest extends QueryScenarios {
    static final String ACCESS = "confluence-access-token";
    static final String CLOUD = "11223344-a1b2-4b33-8c44-def123456789";
    static final String FIXTURE = "../../../../conformance/connectors/atlassian/confluence/scenarios.json";
    private static final String ENDPOINT = "https://api.atlassian.com";
    private static final Set<String> OPERATIONS = new HashSet<>(Arrays.asList("searchPages", "getPage"));

    ConnectorConformanceTest() {
        super(FIXTURE, ENDPOINT, "confluence", OPERATIONS, ACCESS, "", "");
    }

    @Override protected boolean includesOperation(String operation) {
        return OPERATIONS.contains(operation);
    }

    @Override protected QueryAttempt<?> invokeScenario(Call call, JsonNode scenario,
            CredentialProvider<SecretString> access, ProviderHttpTransport transport, int limit) throws Exception {
        ConfluenceClient client = new ConfluenceClient(ENDPOINT, CLOUD, limit, credentialCall ->
                new ConfluenceCredentials("fixture-application", new SecretString("fixture-secret"),
                        access.resolve(credentialCall), new SecretString("fixture-refresh")), transport);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "searchPages":
                return client.searchPages().invoke(call, ConfluenceClient.JSON.treeToValue(input, SearchPagesInput.class));
            case "getPage":
                return client.getPage().invoke(call, ConfluenceClient.JSON.treeToValue(input, GetPageInput.class));
            default: throw new IllegalArgumentException("Unknown Confluence query");
        }
    }
}
