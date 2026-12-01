// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rabbitmq;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.MutationScenarios;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    private static final Set<String> OPERATIONS = declaredOperations();

    private static Set<String> declaredOperations() {
        Set<String> ids = new HashSet<>();
        try (java.io.InputStream resource =
                ConnectorConformanceTest.class.getResourceAsStream(
                        "/META-INF/dex-connectors/rabbitmq/dex-connector.json")) {
            for (JsonNode factory :
                    RabbitMQClient.JSON
                            .readTree(Objects.requireNonNull(resource))
                            .required("factories"))
                ids.add(factory.required("operationId").asText());
            return Collections.unmodifiableSet(ids);
        } catch (java.io.IOException error) {
            throw new IllegalStateException("Invalid RabbitMQ package metadata", error);
        }
    }

    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/rabbitmq/scenarios.json",
                "https://management.example",
                "rabbitmq",
                OPERATIONS,
                "sample-password",
                "",
                "");
    }

    @Override
    protected boolean replayMutation(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            java.util.function.IntSupplier attempted,
            java.util.function.IntSupplier sent)
            throws Exception {
        if (!"publishMessage".equals(scenario.required("operation").asText())) return false;
        String name = scenario.required("name").asText();
        RabbitMQClient client =
                new RabbitMQClient(
                        ignored ->
                                name.endsWith("credentials-unavailable")
                                        ? null
                                        : new RabbitMQCredentials(
                                                "observer", new SecretString("sample-password")),
                        "https://management.example",
                        transport,
                        1 << 20);
        MutationScenarios.replay(
                client.publishMessage(),
                call,
                RabbitMQClient.JSON.treeToValue(
                        scenario.required("input"), PublishMessageInput.class),
                scenario,
                attempted,
                sent);
        return true;
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        RabbitMQClient client =
                new RabbitMQClient(
                        ignored ->
                                new RabbitMQCredentials(
                                        "observer", new SecretString("sample-password")),
                        "https://management.example",
                        transport,
                        limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getQueueMetrics":
                return client.getQueueMetrics()
                        .invoke(
                                call,
                                RabbitMQClient.JSON.treeToValue(input, GetQueueMetricsInput.class));
            default:
                throw new AssertionError("Unrecognized RabbitMQ query");
        }
    }
}
