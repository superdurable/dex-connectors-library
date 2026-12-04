// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleforms;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.googleforms.FormsModels.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    private static final ObjectMapper JSON = new ObjectMapper();

    ConnectorConformanceTest() {
        super(
                "../../../../conformance/connectors/google/forms/scenarios.json",
                "https://forms.googleapis.com/v1",
                "google-forms",
                new HashSet<>(Arrays.asList("getForm", "getResponse", "listResponses")),
                "forms-token-SENTINEL",
                "",
                "");
    }

    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> token,
            ProviderHttpTransport http,
            int limit)
            throws Exception {
        FormsClient forms =
                new FormsClient(
                        "https://forms.googleapis.com",
                        1 << 20,
                        50,
                        c ->
                                FormsCredentials.oauth(
                                        "",
                                        new SecretString(""),
                                        token.resolve(c),
                                        new SecretString("")),
                        http);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getForm":
                return forms.getForm().invoke(call, JSON.treeToValue(input, GetFormInput.class));
            case "getResponse":
                return forms.getResponse()
                        .invoke(call, JSON.treeToValue(input, GetResponseInput.class));
            case "listResponses":
                return forms.listResponses()
                        .invoke(call, JSON.treeToValue(input, ListResponsesInput.class));
            default:
                throw new AssertionError(scenario.required("operation"));
        }
    }
}
