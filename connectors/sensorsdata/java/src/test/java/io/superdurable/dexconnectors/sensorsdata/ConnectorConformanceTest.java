// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sensorsdata;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/sensorsdata/scenarios.json",
                "https://family.demo.sensorsdata.cn",
                "sensorsdata",
                "listCampaigns",
                "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
                "listCampaigns-invalid-credentials",
                "listCampaigns-oversize");
    }

    @org.junit.jupiter.api.Test
    void rejectsUntrustedOrigin() {
        org.junit.jupiter.api.Assertions.assertThrows(
                IllegalArgumentException.class,
                () ->
                        new CampaignCatalog.ListCampaignsOperation(
                                call -> null,
                                "https://example.org/prefix",
                                "production",
                                request -> {
                                    throw new AssertionError();
                                },
                                2097152));
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        CampaignCatalog.ListCampaignsOperation operation =
                new CampaignCatalog.ListCampaignsOperation(
                        credentials,
                        "https://family.demo.sensorsdata.cn",
                        "production",
                        transport,
                        scenario.path("name").asText().equals("listCampaigns-oversize")
                                ? 5
                                : limit);
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(
                                scenario.get("input"), CampaignCatalog.ListCampaignsInput.class));
    }
}
