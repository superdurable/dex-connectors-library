// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dex.Context;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import io.superdurable.dexconnectors.sdk.textgen.TextGenerationRequest;
import java.lang.reflect.Proxy;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Set;

class ConnectorConformanceTest extends QueryScenarios {
    private static final String FIXTURE = "../../../../conformance/connectors/superdurable/llm/scenarios.json";
    private static final ObjectMapper JSON = new ObjectMapper();
    private static final Set<String> OPENAI_SCENARIOS = new HashSet<>(Arrays.asList("generated", "truncated",
            "blocked", "provider-rejected", "invalid-response", "defect-all-fields", "retry-429", "retry-503",
            "transport-before-send"));
    // Set per scenario before invocation because named and gateway connections share request paths.
    private String scenarioRequestOrigin = "";

    ConnectorConformanceTest() {
        super(FIXTURE, "", "llm", "generateText", "sk-llm-conformance-key", "", "");
    }

    @Override
    protected String requestOrigin(String path) {
        return scenarioRequestOrigin;
    }

    @Override
    protected QueryAttempt<?> invokeScenario(Call call, JsonNode scenario, CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport, int limit) throws Exception {
        ObjectNode configuration = connectionConfiguration(scenario.required("name").asText());
        scenarioRequestOrigin = configuration.has("baseUrl")
                ? configuration.get("baseUrl").asText() : "https://api.openai.com/v1";
        GenerateTextQuery query = new GenerateTextQuery(new GenerationConnection(configuration, transport), credentials);
        Call stepCall = Call.create(call.getId(), call.getConnection(), call.getOperation(), newStepContext(), 1);
        return query.invoke(stepCall, JSON.treeToValue(scenario.required("input"), TextGenerationRequest.class));
    }

    // Select the connection by scenario name, as the Go adapter does.
    private static ObjectNode connectionConfiguration(String scenarioName) {
        ObjectNode configuration = JSON.createObjectNode();
        if (scenarioName.startsWith("anthropic-compatible-")) {
            return configuration.put("provider", "anthropic-compatible")
                    .put("baseUrl", "https://gateway.example/anthropic").put("model", "gateway-model");
        }
        if (scenarioName.startsWith("openai-compatible-responses-")) {
            return configuration.put("provider", "openai-compatible").put("baseUrl", "https://gateway.example/v1")
                    .put("model", "gateway-model").put("openaiCompatibleApi", "responses");
        }
        if (!OPENAI_SCENARIOS.contains(scenarioName)) {
            throw new IllegalArgumentException(scenarioName + " has no known llm connection");
        }
        return configuration.put("provider", "openai").put("model", "gpt-6-sol");
    }

    // The Query only requires a present Step Context; it never reads Context state.
    private static Context newStepContext() {
        return (Context) Proxy.newProxyInstance(Context.class.getClassLoader(), new Class<?>[] {Context.class},
                (proxy, method, arguments) -> {
                    switch (method.getName()) {
                        case "hashCode":
                            return System.identityHashCode(proxy);
                        case "equals":
                            return proxy == arguments[0];
                        case "toString":
                            return "ConformanceStepContext";
                        default:
                            throw new UnsupportedOperationException(method.getName());
                    }
                });
    }
}
