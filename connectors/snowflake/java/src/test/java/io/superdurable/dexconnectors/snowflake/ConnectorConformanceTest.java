// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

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
                        "/META-INF/dex-connectors/snowflake/dex-connector.json")) {
            for (JsonNode factory :
                    SnowflakeClient.JSON
                            .readTree(Objects.requireNonNull(resource))
                            .required("factories"))
                ids.add(factory.required("operationId").asText());
            return Collections.unmodifiableSet(ids);
        } catch (java.io.IOException error) {
            throw new IllegalStateException("Invalid Snowflake package metadata", error);
        }
    }

    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/snowflake/scenarios.json",
                "https://myorg-analytics.snowflakecomputing.com",
                "snowflake",
                OPERATIONS,
                "pat-secret-value-0123456789",
                "",
                "");
    }

    @Override
    protected boolean includesOperation(String operation) {
        return OPERATIONS.contains(operation);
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
        SnowflakeClient client =
                new SnowflakeClient(
                        "myorg-analytics",
                        c -> SnowflakeCredentials.programmaticAccessToken(credentials.resolve(c)),
                        transport,
                        java.time.Clock.systemUTC());
        MutationScenarios.replay(
                client.cancelStatement(),
                call,
                SnowflakeClient.JSON.treeToValue(
                        scenario.required("input"), CancelStatementInput.class),
                scenario,
                attempted,
                sent);
        return true;
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit) {
        throw new AssertionError("unknown Snowflake query");
    }
}
