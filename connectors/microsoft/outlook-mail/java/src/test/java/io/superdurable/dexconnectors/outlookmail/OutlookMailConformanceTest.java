// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.MutationScenarios;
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
import java.util.function.IntSupplier;

final class OutlookMailConformanceTest extends QueryScenarios {
    OutlookMailConformanceTest() {
        super(System.getProperty("outlook.conformance.fixture"), OutlookMailClient.GRAPH_API, OutlookMailClient.CONNECTOR_ID,
                new HashSet<>(Arrays.asList("searchMessages", "getMessage", "sendMessage", "replyToMessage",
                        "moveMessage", "setMessageFlags")),
                "OUTLOOK_CONFORMANCE_TOKEN", "", "");
    }

    @Override protected boolean includesOperation(String operation) {
        return "searchMessages".equals(operation) || "getMessage".equals(operation)
                || "sendMessage".equals(operation) || "replyToMessage".equals(operation)
                || "moveMessage".equals(operation) || "setMessageFlags".equals(operation);
    }

    @Override protected List<String> recordedHeaderValues(String name, String value) {
        if ("Prefer".equals(name)) return Arrays.asList(value.split(", "));
        return super.recordedHeaderValues(name, value);
    }

    @Override protected QueryAttempt<?> invokeScenario(Call call, JsonNode scenario,
            CredentialProvider<SecretString> credentials, ProviderHttpTransport transport, int limit) throws Exception {
        OutlookMailClient client = client(credentials, transport, limit);
        if ("getMessage".equals(scenario.required("operation").asText())) {
            return client.getMessage().invoke(call, MessageResults.JSON.treeToValue(scenario.required("input"), GetMessageInput.class));
        }
        return client.searchMessages().invoke(call, MessageResults.JSON.treeToValue(scenario.required("input"), SearchMessagesInput.class));
    }

    @Override protected boolean replayMutation(Call call, JsonNode scenario,
            CredentialProvider<SecretString> credentials, ProviderHttpTransport transport,
            IntSupplier attempted, IntSupplier sent) throws Exception {
        String operation = scenario.required("operation").asText();
        if ("sendMessage".equals(operation)) {
            MutationScenarios.replay(client(credentials, transport, OutlookMailClient.DEFAULT_LIMIT).sendMessage(), call,
                    MessageResults.JSON.treeToValue(scenario.required("input"), SendMessageInput.class),
                    scenario, attempted, sent);
            return true;
        }
        if ("replyToMessage".equals(operation)) {
            MutationScenarios.replay(client(credentials, transport, OutlookMailClient.DEFAULT_LIMIT).replyToMessage(), call,
                    MessageResults.JSON.treeToValue(scenario.required("input"), ReplyToMessageInput.class),
                    scenario, attempted, sent);
            return true;
        }
        if ("moveMessage".equals(operation)) {
            MutationScenarios.replay(client(credentials, transport, OutlookMailClient.DEFAULT_LIMIT).moveMessage(), call,
                    MessageResults.JSON.treeToValue(scenario.required("input"), MoveMessageInput.class),
                    scenario, attempted, sent);
            return true;
        }
        if ("setMessageFlags".equals(operation)) {
            MutationScenarios.replay(client(credentials, transport, OutlookMailClient.DEFAULT_LIMIT).setMessageFlags(), call,
                    MessageResults.JSON.treeToValue(scenario.required("input"), SetMessageFlagsInput.class),
                    scenario, attempted, sent);
            return true;
        }
        return false;
    }

    private static OutlookMailClient client(CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport, long limit) {
        return new OutlookMailClient(
                selected -> new OutlookCredentials(OutlookMailClient.DELEGATED, credentials.resolve(selected),
                        new SecretString(""), "", new SecretString(""), ""),
                "", limit, transport, unexpected -> { throw new AssertionError("Unexpected token refresh"); }, Clock.systemUTC());
    }
}
