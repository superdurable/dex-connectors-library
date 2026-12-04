// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qichacha;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/qichacha/scenarios.json",
                "https://api.qichacha.com",
                "qichacha",
                "getEnterpriseBasicDetails",
                "test-secret",
                "getEnterpriseBasicDetails-missing-key",
                "getEnterpriseBasicDetails-oversize");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        QichachaClient client =
                new QichachaClient(
                        ignored ->
                                new QichachaCredentials(
                                        new SecretString("REDACTED_QCC_APP_KEY"),
                                        new SecretString("REDACTED_QCC_SECRET")),
                        "https://api.qichacha.com",
                        transport,
                        limit,
                        java.time.Clock.fixed(
                                java.time.Instant.parse(
                                        scenario.required("fixedClock").textValue()),
                                java.time.ZoneOffset.UTC));
        return client.getEnterpriseBasicDetails()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(
                                        scenario.get("input"),
                                        GetEnterpriseBasicDetailsInput.class));
    }
}
