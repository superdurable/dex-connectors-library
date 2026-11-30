// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.huaweicloud;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/huaweicloud/scenarios.json",
                "https://iam.myhuaweicloud.com",
                "huaweicloud",
                "listAccessibleProjects",
                "example-account",
                "listAccessibleProjects-defect",
                "listAccessibleProjects-oversizedAuth");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        HuaweiCloudClient client =
                new HuaweiCloudClient(
                        c ->
                                new HuaweiCloudClient.Credentials(
                                        scenario.path("name").asText().endsWith("-wide-credential")
                                                ? new SecretString(
                                                        String.join(
                                                                "",
                                                                java.util.Collections.nCopies(
                                                                        171, "界")))
                                                : credentials.resolve(c),
                                        new SecretString("example-user"),
                                        new SecretString("synthetic-test-password")),
                        transport,
                        scenario.path("name").asText().endsWith("-oversizedAuth") ? 16 : limit);
        return client.listAccessibleProjects()
                .invoke(
                        call,
                        HuaweiCloudClient.JSON.treeToValue(
                                scenario.required("input"), ListAccessibleProjectsInput.class));
    }
}
