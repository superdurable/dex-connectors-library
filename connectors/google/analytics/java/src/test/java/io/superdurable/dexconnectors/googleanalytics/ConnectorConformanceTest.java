// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleanalytics;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.googleanalytics.AnalyticsModels.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    private static final ObjectMapper JSON = new ObjectMapper();

    ConnectorConformanceTest() {
        super(
                "../../../../conformance/connectors/google/analytics/scenarios.json",
                "https://analytics.example",
                "google-analytics-4",
                new HashSet<>(
                        Arrays.asList(
                                "runReport",
                                "getProperty",
                                "listAudiences",
                                "listProperties",
                                "listDataStreams",
                                "runRealtimeReport")),
                "test-analytics-token",
                "",
                "");
    }

    @org.junit.jupiter.api.Test
    void rejectsAnEscapedBearerTokenBeforeProjectingPropertyMetadata() throws Exception {
        String response =
                "{\"name\":\"properties/42\",\"displayName\":\"\\u0074est-analytics-token\",\"timeZone\":\"UTC\"}";
        AnalyticsClient client =
                new AnalyticsClient(
                        "",
                        "",
                        0,
                        call ->
                                new AnalyticsCredentials(
                                        "id",
                                        new SecretString("secret"),
                                        new SecretString("test-analytics-token"),
                                        new SecretString("refresh")),
                        request ->
                                ProviderHttpResponse.buffered(
                                        200,
                                        ProviderHttpHeaders.EMPTY,
                                        response.getBytes(
                                                java.nio.charset.StandardCharsets.UTF_8)));
        Call call =
                Call.create(
                        CallId.of("61a2326b-dea4-5c92-987e-58e7d98bc451"),
                        new ConnectionRef("google-analytics-4", "google-analytics-4"),
                        new OperationRef("google-analytics-4", "getProperty"),
                        null,
                        1);
        QueryAttempt<Property> attempt =
                client.getProperty().invoke(call, new GetPropertyInput("42"));
        org.junit.jupiter.api.Assertions.assertEquals("defect", attempt.getBranch());
        org.junit.jupiter.api.Assertions.assertEquals("", attempt.getValue().displayName);
    }

    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> token,
            ProviderHttpTransport http,
            int limit)
            throws Exception {
        AnalyticsClient client =
                new AnalyticsClient(
                        "https://analytics.example",
                        "https://analytics.example",
                        2097152,
                        c ->
                                new AnalyticsCredentials(
                                        "test-client",
                                        new SecretString("test-client-secret"),
                                        scenario.path("name").asText().equals("getProperty-defect")
                                                ? new SecretString("")
                                                : token.resolve(c),
                                        new SecretString("test-refresh-token")),
                        http);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "runReport":
                return client.runReport()
                        .invoke(call, JSON.treeToValue(input, RunReportInput.class));
            case "getProperty":
                return client.getProperty()
                        .invoke(call, JSON.treeToValue(input, GetPropertyInput.class));
            case "listAudiences":
                return client.listAudiences()
                        .invoke(call, JSON.treeToValue(input, ListAudiencesInput.class));
            case "listProperties":
                return client.listProperties()
                        .invoke(call, JSON.treeToValue(input, ListPropertiesInput.class));
            case "listDataStreams":
                return client.listDataStreams()
                        .invoke(call, JSON.treeToValue(input, ListDataStreamsInput.class));
            case "runRealtimeReport":
                return client.runRealtimeReport()
                        .invoke(call, JSON.treeToValue(input, RunRealtimeReportInput.class));
            default:
                throw new AssertionError(scenario);
        }
    }
}
