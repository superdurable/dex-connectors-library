// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import java.time.Clock;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;

final class OutlookMailConformanceTest extends QueryScenarios {
    OutlookMailConformanceTest() {
        super(System.getProperty("outlook.conformance.fixture"), OutlookMailClient.GRAPH_API, OutlookMailClient.CONNECTOR_ID,
                new HashSet<>(Arrays.asList("searchMessages", "getMessage")), "OUTLOOK_CONFORMANCE_TOKEN", "", "");
    }

    @Override protected boolean includesOperation(String operation) {
        return "searchMessages".equals(operation) || "getMessage".equals(operation);
    }

    @Override protected List<String> recordedHeaderValues(String name, String value) {
        if ("Prefer".equals(name)) return Arrays.asList(value.split(", "));
        return super.recordedHeaderValues(name, value);
    }

    @Override protected QueryAttempt<?> invokeScenario(Call call, JsonNode scenario,
            CredentialProvider<SecretString> credentials, ProviderHttpTransport transport, int limit) throws Exception {
        OutlookMailClient client = new OutlookMailClient(
                selected -> new OutlookCredentials(OutlookMailClient.DELEGATED, credentials.resolve(selected),
                        new SecretString(""), "", new SecretString(""), ""),
                "", limit, transport, unexpected -> { throw new AssertionError("Unexpected token refresh"); }, Clock.systemUTC());
        if ("getMessage".equals(scenario.required("operation").asText())) {
            return client.getMessage().invoke(call, MessageResults.JSON.treeToValue(scenario.required("input"), GetMessageInput.class));
        }
        return client.searchMessages().invoke(call, MessageResults.JSON.treeToValue(scenario.required("input"), SearchMessagesInput.class));
    }
}
