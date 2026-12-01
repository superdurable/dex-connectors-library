// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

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
    static final String ACCESS = "jira-access-token";
    static final String CLOUD = "e8593910-abe3-4b2e-8a84-b790ff56a2db";
    static final String FIXTURE = "../../../../conformance/connectors/atlassian/jira/scenarios.json";
    private static final String ENDPOINT = "https://api.atlassian.com";
    private static final Set<String> OPERATIONS = new HashSet<>(Arrays.asList("searchIssues", "getIssue"));

    ConnectorConformanceTest() {
        super(FIXTURE, ENDPOINT + "/ex/jira/" + CLOUD + "/rest/api/3", "jira", OPERATIONS, ACCESS, "", "");
    }

    @Override protected boolean includesOperation(String operation) {
        return OPERATIONS.contains(operation);
    }

    @Override protected QueryAttempt<?> invokeScenario(Call call, JsonNode scenario,
            CredentialProvider<SecretString> access, ProviderHttpTransport transport, int limit) throws Exception {
        JiraClient client = client(access, transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "searchIssues":
                return client.searchIssues().invoke(call, JiraClient.JSON.treeToValue(input, SearchIssuesInput.class));
            case "getIssue":
                return client.getIssue().invoke(call, JiraClient.JSON.treeToValue(input, GetIssueInput.class));
            default: throw new IllegalArgumentException("Unknown Jira query");
        }
    }

    private static JiraClient client(CredentialProvider<SecretString> access,
            ProviderHttpTransport transport, int limit) {
        return new JiraClient(ENDPOINT, CLOUD, limit, credentialCall ->
                new JiraCredentials("fixture-application", new SecretString("fixture-secret"),
                        access.resolve(credentialCall), new SecretString("fixture-refresh")), transport);
    }
}
