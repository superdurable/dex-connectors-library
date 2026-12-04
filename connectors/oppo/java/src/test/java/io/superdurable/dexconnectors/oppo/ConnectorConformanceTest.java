// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oppo;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.time.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/oppo/scenarios.json",
                "https://api.push.oppomobile.com",
                "oppo",
                "getPushQuota",
                "test-master-secret",
                "getPushQuota-defect",
                "");
    }

    @Override
    protected String requestOrigin(String path) {
        if ("/server/v1/auth".equals(path)) return "https://api.push.oppomobile.com";
        if ("/server/v1/feedback/fetch_push_permit".equals(path))
            return "https://feedback.push.oppomobile.com";
        throw new AssertionError("Unexpected provider path");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        OppoClient client =
                new OppoClient(
                        c ->
                                new OppoClient.Credentials(
                                        new SecretString("test-app-key"), credentials.resolve(c)),
                        transport,
                        limit);
        return new GetPushQuotaQuery(
                        client, Clock.fixed(Instant.ofEpochMilli(1731510000000L), ZoneOffset.UTC))
                .invoke(
                        call,
                        OppoClient.JSON.treeToValue(
                                scenario.required("input"), GetPushQuotaInput.class));
    }
}
