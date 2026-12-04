// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.baishancloud;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/baishancloud/scenarios.json",
                "https://cdn.api.baishan.com",
                "baishancloud",
                "describeDomain",
                "secretToken",
                "",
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
        String name = scenario.required("name").asText();
        if (name.endsWith("-reserved-token")) credentials = ignored -> new SecretString("x+&%/#");
        if (name.endsWith("-bad-token")) credentials = ignored -> new SecretString("bad token");
        BaishanCloudClient client =
                new BaishanCloudClient(
                        credentials,
                        transport,
                        BaishanCloudClient.DEFAULT_BASE_URL,
                        name.endsWith("-oversized") ? 16 : limit);
        return client.describeDomain()
                .invoke(
                        call,
                        BaishanCloudClient.JSON.treeToValue(
                                scenario.required("input"), DescribeDomainInput.class));
    }
}
