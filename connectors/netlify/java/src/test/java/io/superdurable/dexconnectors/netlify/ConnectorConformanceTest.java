// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.MutationScenarios;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    private static final Set<String> OPERATIONS = declaredOperations();

    private static Set<String> declaredOperations() {
        Set<String> ids = new HashSet<>();
        try (java.io.InputStream resource =
                ConnectorConformanceTest.class.getResourceAsStream(
                        "/META-INF/dex-connectors/netlify/dex-connector.json")) {
            for (JsonNode factory :
                    NetlifyClient.JSON
                            .readTree(Objects.requireNonNull(resource))
                            .required("factories"))
                ids.add(factory.required("operationId").asText());
            return Collections.unmodifiableSet(ids);
        } catch (java.io.IOException error) {
            throw new IllegalStateException("Invalid Netlify package metadata", error);
        }
    }

    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/netlify/scenarios.json",
                "https://api.netlify.com",
                "netlify",
                OPERATIONS,
                "test-accesstoken",
                "sites-missing-credentials",
                "");
    }

    @Override
    protected boolean replayMutation(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            java.util.function.IntSupplier attempted,
            java.util.function.IntSupplier sent)
            throws Exception {
        NetlifyClient client =
                new NetlifyClient(credentials, "https://api.netlify.com", transport, 2 << 20);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "deleteSite":
                MutationScenarios.replay(
                        client.deleteSite(),
                        call,
                        NetlifyClient.JSON.treeToValue(input, DeleteSiteInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "cancelDeploy":
                MutationScenarios.replay(
                        client.cancelDeploy(),
                        call,
                        NetlifyClient.JSON.treeToValue(input, CancelDeployInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            default:
                return false;
        }
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        NetlifyClient client =
                new NetlifyClient(credentials, "https://api.netlify.com", transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "listSites":
                return client.listSites()
                        .invoke(call, NetlifyClient.JSON.treeToValue(input, ListSitesInput.class));
            case "listDeploys":
                return client.listDeploys()
                        .invoke(
                                call,
                                NetlifyClient.JSON.treeToValue(input, ListDeploysInput.class));
            case "getSite":
                return client.getSite()
                        .invoke(call, NetlifyClient.JSON.treeToValue(input, GetSiteInput.class));
            case "getDeploy":
                return client.getDeploy()
                        .invoke(call, NetlifyClient.JSON.treeToValue(input, GetDeployInput.class));
            default:
                throw new AssertionError("Unrecognized Netlify query");
        }
    }
}
