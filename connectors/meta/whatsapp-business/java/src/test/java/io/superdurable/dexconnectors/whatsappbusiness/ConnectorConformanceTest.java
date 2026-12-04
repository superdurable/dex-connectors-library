// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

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
                        "/META-INF/dex-connectors/meta/whatsapp-business/dex-connector.json")) {
            for (JsonNode factory :
                    WhatsAppClient.JSON
                            .readTree(Objects.requireNonNull(resource))
                            .required("factories"))
                ids.add(factory.required("operationId").asText());
            return Collections.unmodifiableSet(ids);
        } catch (java.io.IOException error) {
            throw new IllegalStateException("Invalid WhatsApp package metadata", error);
        }
    }

    ConnectorConformanceTest() {
        super(
                "../../../../conformance/connectors/meta/whatsapp-business/scenarios.json",
                "https://graph.facebook.com",
                "whatsapp-business",
                OPERATIONS,
                "test-system-user-token",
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
        WhatsAppClient client =
                new WhatsAppClient(credentials, "https://graph.facebook.com", transport, 1 << 20);
        switch (scenario.required("operation").asText()) {
            case "sendTextMessage":
                MutationScenarios.replay(
                        client.sendTextMessage(),
                        call,
                        WhatsAppClient.JSON.treeToValue(
                                scenario.required("input"), SendTextMessageInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "sendTemplateMessage":
                MutationScenarios.replay(
                        client.sendTemplateMessage(),
                        call,
                        WhatsAppClient.JSON.treeToValue(
                                scenario.required("input"), SendTemplateMessageInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            default:
                return false;
        }
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        WhatsAppClient client =
                new WhatsAppClient(credentials, "https://graph.facebook.com", transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "listPhoneNumbers":
                return client.listPhoneNumbers()
                        .invoke(
                                call,
                                WhatsAppClient.JSON.treeToValue(
                                        input, ListPhoneNumbersInput.class));
            default:
                throw new AssertionError("Unrecognized WhatsApp query");
        }
    }
}
