// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qingcloud;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/qingcloud/scenarios.json",
                "https://api.qingcloud.com",
                "qingcloud",
                "describeZones",
                "REDACTED_QINGCLOUD_ACCESS_KEY",
                "describeZones-defect",
                "describeZones-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        QingCloudClient client =
                new QingCloudClient(
                        c ->
                                new QingCloudClient.Credentials(
                                        scenario.path("name").asText().endsWith("-punctuation-key")
                                                ? "demo*~+/=!"
                                                : credentials.resolve(c).reveal(),
                                        new SecretString("REDACTED_QINGCLOUD_SECRET")),
                        transport,
                        scenario.path("name").asText().contains("-oversized-") ? 16 : limit);
        return new DescribeZonesQuery(
                        client,
                        java.time.Clock.fixed(
                                java.time.Instant.parse(scenario.required("fixedClock").asText()),
                                java.time.ZoneOffset.UTC))
                .invoke(call, new DescribeZonesInput());
    }
}
