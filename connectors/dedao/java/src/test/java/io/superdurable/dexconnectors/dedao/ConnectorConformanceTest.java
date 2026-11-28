// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dedao;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/dedao/scenarios.json",
                "https://openapi.biji.com",
                "dedao",
                "getNoteTaskStatus",
                "gk_live_test-secret",
                "getNoteTaskStatus-missing-key",
                "getNoteTaskStatus-oversize");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        DedaoClient client =
                new DedaoClient(
                        current ->
                                new Credentials(
                                        credentials.resolve(current),
                                        new SecretString(
                                                scenario.path("name")
                                                                .asText()
                                                                .endsWith("-missing-client-id")
                                                        ? ""
                                                        : "cli_test-client")),
                        "https://openapi.biji.com",
                        transport,
                        limit);
        return client.getNoteTaskStatus()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), GetNoteTaskStatusInput.class));
    }
}
