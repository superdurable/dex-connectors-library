// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiniu;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.time.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/qiniu/scenarios.json",
                "http://127.0.0.1:12345",
                "qiniu",
                "listBuckets",
                "test-secret-key",
                "listBuckets-defect",
                "");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        QiniuClient client =
                new QiniuClient(
                        c ->
                                new QiniuClient.Credentials(
                                        new SecretString("test-access-key"),
                                        credentials.resolve(c)),
                        transport,
                        scenario.path("name").asText().contains("-oversized") ? 16 : 262144,
                        scenario.path("name").asText().endsWith("-gateway")
                                ? "http://127.0.0.1:12345/region/v1"
                                : "http://127.0.0.1:12345");
        return new ListBucketsQuery(
                        client, Clock.fixed(Instant.parse("2026-11-14T00:30:05Z"), ZoneOffset.UTC))
                .invoke(
                        call,
                        QiniuClient.JSON.treeToValue(
                                scenario.required("input"), ListBucketsInput.class));
    }
}
