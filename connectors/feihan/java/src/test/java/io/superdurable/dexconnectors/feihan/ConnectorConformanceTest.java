// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.feihan;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/feihan/scenarios.json",
                "https://api2.ofpay.com",
                "feihan",
                "queryRechargeOrder",
                "project-password",
                "queryRechargeOrder-missing-password",
                "queryRechargeOrder-oversize");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        FeihanClient client =
                new FeihanClient(
                        c ->
                                new Credentials(
                                        "A12345",
                                        credentials.resolve(c),
                                        new SecretString("private-key")),
                        "https://api2.ofpay.com",
                        transport,
                        limit);
        return client.queryRechargeOrder()
                .invoke(
                        call,
                        FeihanClient.JSON.treeToValue(
                                scenario.required("input"), QueryRechargeOrderInput.class));
    }
}
