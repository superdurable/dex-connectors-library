// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.MutationScenarios;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;
import java.util.function.IntSupplier;

class ConnectorConformanceTest extends QueryScenarios {
    static final String TOKEN = "pipedrive-unit-test-api-token";
    private static final String ORIGIN = "http://127.0.0.1:12345";
    private static final Set<String> OPERATIONS =
            new HashSet<>(
                    Arrays.asList(
                            "getObject",
                            "listObjects",
                            "searchObjects",
                            "createObject",
                            "updateObject",
                            "upsertObject"));

    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/pipedrive/scenarios.json",
                ORIGIN,
                "pipedrive",
                OPERATIONS,
                TOKEN,
                "",
                "");
    }

    @Override
    protected boolean replayMutation(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> token,
            ProviderHttpTransport transport,
            IntSupplier attempted,
            IntSupplier sent)
            throws Exception {
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "createObject":
                MutationScenarios.replay(
                        client(token, transport, 1 << 20).createObject(),
                        call,
                        PipedriveClient.JSON.treeToValue(input, CreateObjectInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateObject":
                MutationScenarios.replay(
                        client(token, transport, 1 << 20).updateObject(),
                        call,
                        PipedriveClient.JSON.treeToValue(input, UpdateObjectInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "upsertObject":
                MutationScenarios.replay(
                        client(token, transport, 1 << 20).upsertObject(),
                        call,
                        PipedriveClient.JSON.treeToValue(input, UpsertObjectInput.class),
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
            CredentialProvider<SecretString> token,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        PipedriveClient client = client(token, transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getObject":
                return client.getObject()
                        .invoke(
                                call,
                                PipedriveClient.JSON.treeToValue(input, GetObjectInput.class));
            case "listObjects":
                return client.listObjects()
                        .invoke(
                                call,
                                PipedriveClient.JSON.treeToValue(input, ListObjectsInput.class));
            case "searchObjects":
                return client.searchObjects()
                        .invoke(
                                call,
                                PipedriveClient.JSON.treeToValue(input, SearchObjectsInput.class));
            default:
                throw new AssertionError("Unexpected Pipedrive query");
        }
    }

    private static PipedriveClient client(
            CredentialProvider<SecretString> token, ProviderHttpTransport transport, int limit) {
        return new PipedriveClient(
                ORIGIN,
                limit,
                current -> PipedriveCredentials.apiToken(token.resolve(current)),
                transport,
                transport);
    }
}
