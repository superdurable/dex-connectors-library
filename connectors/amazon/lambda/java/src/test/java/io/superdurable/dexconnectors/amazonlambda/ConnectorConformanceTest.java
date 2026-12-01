// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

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
                        "/META-INF/dex-connectors/amazon/lambda/dex-connector.json")) {
            for (JsonNode factory :
                    LambdaClient.JSON
                            .readTree(Objects.requireNonNull(resource))
                            .required("factories"))
                ids.add(factory.required("operationId").asText());
            return Collections.unmodifiableSet(ids);
        } catch (java.io.IOException error) {
            throw new IllegalStateException("Invalid Lambda package metadata", error);
        }
    }

    ConnectorConformanceTest() {
        super(
                "../../../../conformance/connectors/amazon/lambda/scenarios.json",
                "http://127.0.0.1:12345",
                "amazon-lambda",
                OPERATIONS,
                "lambda-test-secret",
                "",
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
        LambdaClient client =
                new LambdaClient(
                        "eu-west-1",
                        "http://127.0.0.1:12345",
                        2 << 20,
                        c ->
                                new LambdaCredentials(
                                        new SecretString("AKIALAMBDACONNECTOR"),
                                        credentials.resolve(c),
                                        null),
                        transport,
                        java.time.Clock.fixed(
                                java.time.Instant.parse("2026-10-30T00:00:00Z"),
                                java.time.ZoneOffset.UTC));
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "deleteFunction":
                MutationScenarios.replay(
                        client.deleteFunction(),
                        call,
                        LambdaClient.JSON.treeToValue(input, DeleteFunctionInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateFunctionDescription":
                MutationScenarios.replay(
                        client.updateFunctionDescription(),
                        call,
                        LambdaClient.JSON.treeToValue(input, UpdateFunctionDescriptionInput.class),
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
        LambdaClient client =
                new LambdaClient(
                        "eu-west-1",
                        "http://127.0.0.1:12345",
                        limit,
                        c ->
                                new LambdaCredentials(
                                        new SecretString("AKIALAMBDACONNECTOR"),
                                        credentials.resolve(c),
                                        null),
                        transport,
                        java.time.Clock.fixed(
                                java.time.Instant.parse("2026-10-30T00:00:00Z"),
                                java.time.ZoneOffset.UTC));
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getFunction":
                return client.getFunction()
                        .invoke(call, LambdaClient.JSON.treeToValue(input, GetFunctionInput.class));
            case "listFunctions":
                return client.listFunctions()
                        .invoke(
                                call,
                                LambdaClient.JSON.treeToValue(input, ListFunctionsInput.class));
            default:
                throw new AssertionError("Unrecognized Lambda query");
        }
    }
}
