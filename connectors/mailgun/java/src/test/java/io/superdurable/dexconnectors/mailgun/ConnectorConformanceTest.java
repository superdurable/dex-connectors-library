// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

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
                        "/META-INF/dex-connectors/mailgun/dex-connector.json")) {
            for (JsonNode factory :
                    MailgunClient.JSON
                            .readTree(Objects.requireNonNull(resource))
                            .required("factories"))
                ids.add(factory.required("operationId").asText());
            return Collections.unmodifiableSet(ids);
        } catch (java.io.IOException error) {
            throw new IllegalStateException("Invalid Mailgun package metadata", error);
        }
    }

    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/mailgun/scenarios.json",
                "https://api.mailgun.net",
                "mailgun",
                OPERATIONS,
                "test-key-123",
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
        if (!"sendMessage".equals(scenario.required("operation").asText())) return false;
        String name = scenario.required("name").asText();
        MailgunClient client =
                new MailgunClient(
                        name.endsWith("-missing-credentials")
                                ? ignored -> new SecretString("")
                                : credentials,
                        "https://api.mailgun.net",
                        transport,
                        name.equals("sendMessage-oversized") ? 16 : 1 << 20);
        MutationScenarios.replay(
                client.sendMessage(),
                call,
                MailgunClient.JSON.treeToValue(scenario.required("input"), SendMessageInput.class),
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
        MailgunClient client =
                new MailgunClient(credentials, "https://api.mailgun.net", transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "listDomains":
                return client.listDomains()
                        .invoke(
                                call,
                                MailgunClient.JSON.treeToValue(input, ListDomainsInput.class));
            case "getEvents":
                return client.getEvents()
                        .invoke(call, MailgunClient.JSON.treeToValue(input, GetEventsInput.class));
            default:
                throw new AssertionError("Unrecognized Mailgun query");
        }
    }
}
