// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.ucloud;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/ucloud/scenarios.json",
                "https://api.ucloud.cn",
                "ucloud",
                "getRegion",
                "test-public-key",
                "getRegion-defect",
                "getRegion-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        UCloudClient client =
                new UCloudClient(
                        c ->
                                new UCloudClient.Credentials(
                                        credentials.resolve(c),
                                        new SecretString("test-private-key")),
                        transport,
                        limit);
        return client.getRegion().invoke(call, new GetRegionInput());
    }
}
