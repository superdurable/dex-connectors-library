// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlesearchconsole;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleModels.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    private static final ObjectMapper JSON = new ObjectMapper();

    ConnectorConformanceTest() {
        super(
                "../../../../conformance/connectors/google/search-console/scenarios.json",
                "https://sites.example",
                "google-search-console",
                new HashSet<>(
                        Arrays.asList(
                                "listSites",
                                "getSite",
                                "querySearchAnalytics",
                                "listSitemaps",
                                "getSitemap",
                                "inspectURL")),
                "test-search-console-token",
                "",
                "");
    }

    @org.junit.jupiter.api.Test
    void rejectsAnEscapedBearerTokenBeforeProjectingSiteMetadata() throws Exception {
        String response =
                "{\"siteUrl\":\"sc-domain:example.com\",\"permissionLevel\":\"\\u0074est-search-console-token\",\"timeZone\":\"UTC\"}";
        SearchConsoleClient client =
                new SearchConsoleClient(
                        "",
                        "",
                        0,
                        call ->
                                new SearchConsoleCredentials(
                                        "id",
                                        new SecretString("secret"),
                                        new SecretString("test-search-console-token"),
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
                        new ConnectionRef("google-search-console", "google-search-console"),
                        new OperationRef("google-search-console", "getSite"),
                        null,
                        1);
        QueryAttempt<Site> attempt =
                client.getSite().invoke(call, new GetSiteInput("sc-domain:example.com"));
        org.junit.jupiter.api.Assertions.assertEquals("defect", attempt.getBranch());
        org.junit.jupiter.api.Assertions.assertEquals("", attempt.getValue().siteUrl);
    }

    @org.junit.jupiter.api.Test
    void rejectsMalformedAndOutOfRangeSitemapCounts() throws Exception {
        String path = "https://example.com/sitemap.xml";
        Call call =
                Call.create(
                        CallId.of("61a2326b-dea4-5c92-987e-58e7d98bc451"),
                        new ConnectionRef("google-search-console", "google-search-console"),
                        new OperationRef("google-search-console", "getSitemap"),
                        null,
                        1);
        for (String count :
                Arrays.asList("-1", "1e1", "1.5", "9223372036854775808", "\"01\"", "{}")) {
            String body = "{\"path\":\"" + path + "\",\"errors\":" + count + "}";
            SearchConsoleClient client =
                    new SearchConsoleClient(
                            "",
                            "",
                            0,
                            c ->
                                    new SearchConsoleCredentials(
                                            "client",
                                            new SecretString(""),
                                            new SecretString("token"),
                                            new SecretString("")),
                            request ->
                                    ProviderHttpResponse.buffered(
                                            200,
                                            ProviderHttpHeaders.EMPTY,
                                            body.getBytes(
                                                    java.nio.charset.StandardCharsets.UTF_8)));
            QueryAttempt<Sitemap> result =
                    client.getSitemap()
                            .invoke(call, new GetSitemapInput("sc-domain:example.com", path));
            org.junit.jupiter.api.Assertions.assertEquals(
                    "invalidResponse", result.getBranch(), count);
        }
    }

    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> token,
            ProviderHttpTransport http,
            int limit)
            throws Exception {
        SearchConsoleClient client =
                new SearchConsoleClient(
                        "https://sites.example",
                        "https://sites.example",
                        1048576,
                        c ->
                                new SearchConsoleCredentials(
                                        "test-client",
                                        new SecretString("test-client-secret"),
                                        scenario.path("name").asText().equals("listSites-defect")
                                                ? new SecretString("")
                                                : token.resolve(c),
                                        new SecretString("test-refresh-token")),
                        http);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "listSites":
                return client.listSites()
                        .invoke(call, JSON.treeToValue(input, ListSitesInput.class));
            case "getSite":
                return client.getSite().invoke(call, JSON.treeToValue(input, GetSiteInput.class));
            case "querySearchAnalytics":
                return client.querySearchAnalytics()
                        .invoke(call, JSON.treeToValue(input, QuerySearchAnalyticsInput.class));
            case "listSitemaps":
                return client.listSitemaps()
                        .invoke(call, JSON.treeToValue(input, ListSitemapsInput.class));
            case "getSitemap":
                return client.getSitemap()
                        .invoke(call, JSON.treeToValue(input, GetSitemapInput.class));
            case "inspectURL":
                return client.inspectURL()
                        .invoke(call, JSON.treeToValue(input, InspectURLInput.class));
            default:
                throw new AssertionError(scenario);
        }
    }
}
