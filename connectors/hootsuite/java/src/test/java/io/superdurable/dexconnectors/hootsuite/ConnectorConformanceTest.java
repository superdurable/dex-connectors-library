// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.MutationScenarios;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;
import java.util.function.IntSupplier;

class ConnectorConformanceTest extends QueryScenarios {
    private static final String ENDPOINT = "http://127.0.0.1:12345";
    private static final Set<String> OPERATIONS =
            new HashSet<>(
                    Arrays.asList(
                            "getMessage",
                            "listScheduledPosts",
                            "listSocialProfiles",
                            "deleteMessage",
                            "schedulePost"));

    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/hootsuite/scenarios.json",
                ENDPOINT,
                "hootsuite",
                OPERATIONS,
                "test-hootsuite-token",
                "listSocialProfiles-defect",
                "");
    }

    @Override
    protected boolean replayMutation(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> keys,
            ProviderHttpTransport transport,
            IntSupplier attempted,
            IntSupplier sent)
            throws Exception {
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "deleteMessage":
                MutationScenarios.replay(
                        client(keys, transport, 1 << 20).deleteMessage(),
                        call,
                        HootsuiteClient.JSON.treeToValue(input, DeleteMessageInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "schedulePost":
                MutationScenarios.replay(
                        client(keys, transport, 1 << 20).schedulePost(),
                        call,
                        HootsuiteClient.JSON.treeToValue(input, SchedulePostInput.class),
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
            CredentialProvider<SecretString> keys,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        HootsuiteClient client = client(keys, transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getMessage":
                return client.getMessage()
                        .invoke(
                                call,
                                HootsuiteClient.JSON.treeToValue(input, GetMessageInput.class));
            case "listScheduledPosts":
                return client.listScheduledPosts()
                        .invoke(
                                call,
                                HootsuiteClient.JSON.treeToValue(
                                        input, ListScheduledPostsInput.class));
            case "listSocialProfiles":
                return client.listSocialProfiles().invoke(call, new ListSocialProfilesInput());
            default:
                throw new AssertionError("Unexpected Hootsuite scenario");
        }
    }

    private static HootsuiteClient client(
            CredentialProvider<SecretString> keys, ProviderHttpTransport transport, int limit) {
        return new HootsuiteClient(
                c ->
                        new HootsuiteCredentials(
                                "test-id",
                                new SecretString("test-app-secret"),
                                keys.resolve(c),
                                new SecretString("test-refresh-secret")),
                ENDPOINT,
                transport,
                limit);
    }
}
