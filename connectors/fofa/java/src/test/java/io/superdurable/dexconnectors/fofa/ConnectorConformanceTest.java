// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fofa;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import java.util.Collections;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/fofa/scenarios.json",
                "https://fofa.info",
                "fofa",
                Collections.singleton("searchDomainAssets"),
                "test-secret",
                "",
                "");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit) throws Exception {
        FofaClient client = new FofaClient(credentials, limit, transport);
        SearchDomainAssetsInput input = FofaClient.JSON.treeToValue(
                scenario.required("input"), SearchDomainAssetsInput.class);
        return client.searchDomainAssets().invoke(call, input);
    }
}
