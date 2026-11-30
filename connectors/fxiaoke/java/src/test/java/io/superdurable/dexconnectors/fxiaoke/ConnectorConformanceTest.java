// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fxiaoke;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/fxiaoke/scenarios.json",
                "https://open.fxiaoke.com",
                "fxiaoke",
                "listObjectMetadata",
                "app-secret",
                "",
                "");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> keys,
            ProviderHttpTransport http,
            int limit)
            throws Exception {
        String name = scenario.path("name").asText();
        java.util.Iterator<JsonNode> exchanges = scenario.path("exchanges").elements();
        ObjectCatalog.ListObjectMetadataOperation query =
                new ObjectCatalog.ListObjectMetadataOperation(
                        "open.fxiaoke.com",
                        "employee-123",
                        c ->
                                new ObjectCatalog.Credentials(
                                        name.endsWith("-defect") ? "" : "FSAID_123",
                                        keys.resolve(c),
                                        new SecretString("permanent-code")),
                        http,
                        name.endsWith("-oversized") ? 16 : 1048576,
                        () ->
                                java.util.UUID.fromString(
                                        exchanges
                                                .next()
                                                .path("query")
                                                .path("thirdTraceId")
                                                .get(0)
                                                .asText()));
        return query.invoke(call, new ListObjectMetadataInput());
    }
}
