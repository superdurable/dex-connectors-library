// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.honor;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/honor/scenarios.json",
                "https://appmarket-openapi-drcn.cloud.honor.com",
                "honor",
                "lookupAppID",
                "test-secret",
                "",
                "");
    }

    @Override
    protected String requestOrigin(String path) {
        return path.equals("/auth/token")
                ? "https://iam.developer.honor.com"
                : super.requestOrigin(path);
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        HonorClient client =
                new HonorClient(
                        c ->
                                new HonorClient.Credentials(
                                        new SecretString("test-client"), credentials.resolve(c)),
                        transport,
                        limit);
        return client.lookupAppID()
                .invoke(
                        call,
                        HonorClient.JSON.treeToValue(
                                scenario.required("input"), LookupAppIDInput.class));
    }
}
