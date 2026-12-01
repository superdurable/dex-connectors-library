// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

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
                        "/META-INF/dex-connectors/superdurable/webhook/dex-connector.json")) {
            for (JsonNode factory :
                    WebhookClient.JSON
                            .readTree(Objects.requireNonNull(resource))
                            .required("factories"))
                if (!"trigger".equals(factory.required("kind").asText()))
                    ids.add(factory.required("operationId").asText());
            return Collections.unmodifiableSet(ids);
        } catch (java.io.IOException error) {
            throw new IllegalStateException("Invalid Webhook package metadata", error);
        }
    }

    ConnectorConformanceTest() {
        super(
                "../../../../conformance/connectors/superdurable/webhook/scenarios.json",
                "https://receiver.example",
                "webhook",
                OPERATIONS,
                "SENTINEL-SIGNING-SECRET",
                "",
                "");
    }

    @Override
    protected boolean includesOperation(String operation) {
        return OPERATIONS.contains(operation);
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
        if (!"sendEvent".equals(scenario.required("operation").asText())) return false;
        String url =
                scenario.required("name").asText().equals("defect-no-delivery-url")
                        ? ""
                        : "https://receiver.example/events";
        WebhookClient client =
                new WebhookClient(
                        credentials,
                        url,
                        1 << 20,
                        transport,
                        java.time.Clock.fixed(
                                java.time.Instant.ofEpochSecond(1790769600),
                                java.time.ZoneOffset.UTC));
        MutationScenarios.replay(
                client.sendEvent(),
                call,
                WebhookClient.JSON.treeToValue(scenario.required("input"), SendEventInput.class),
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
        throw new AssertionError("Unexpected webhook query");
    }
}
