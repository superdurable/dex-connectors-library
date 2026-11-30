// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import okhttp3.*;

import java.net.URI;
import java.time.*;
import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    private final ThreadLocal<Deque<String>> origins = new ThreadLocal<>();

    ConnectorConformanceTest() {
        super(
                "../../../../conformance/connectors/superdurable/web-feed/scenarios.json",
                "",
                "web-feed",
                new HashSet<>(
                        Arrays.asList(
                                "readFeed",
                                "readSitemap",
                                "readPage",
                                "discoverFeeds",
                                "readPageMetadata")),
                "",
                "",
                "");
    }

    @Override
    protected String requestOrigin(String path) {
        return origins.get().remove();
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            io.superdurable.dexconnectors.sdk.Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> unused,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        JsonNode input = scenario.required("input");
        Deque<String> expectedOrigins = new ArrayDeque<>();
        if (!scenario.path("exchanges").isEmpty()) {
            URI target = URI.create(input.required("url").asText().trim());
            for (JsonNode exchange : scenario.path("exchanges")) {
                String host = target.getHost();
                int port = target.getPort();
                expectedOrigins.add(
                        "https://"
                                + host
                                + (port < 0 || ("http".equals(target.getScheme()) && port == 80)
                                        ? ""
                                        : ":" + port));
                JsonNode location = exchange.path("headers").get("Location");
                if (location != null) target = target.resolve(location.asText());
            }
        }
        origins.set(expectedOrigins);
        try {
            WebFeedClient client =
                    new WebFeedClient(
                            new WebFeedClient.Config(),
                            Clock.fixed(
                                    Instant.parse(scenario.required("fixedClock").asText()),
                                    ZoneOffset.UTC),
                            request -> {
                                ProviderHttpRequest.Builder sent =
                                        ProviderHttpRequest.newBuilder(
                                                "GET", request.url().toString());
                                for (String name : request.headers().names())
                                    sent.header(name, request.header(name));
                                try (ProviderHttpResponse recorded = transport.send(sent.build())) {
                                    Response.Builder result =
                                            new Response.Builder()
                                                    .request(request)
                                                    .code(recorded.getStatusCode())
                                                    .protocol(Protocol.HTTP_1_1)
                                                    .message("recorded");
                                    recorded.getHeaders()
                                            .asMap()
                                            .forEach(
                                                    (name, values) ->
                                                            values.forEach(
                                                                    value ->
                                                                            result.addHeader(
                                                                                    name, value)));
                                    return result.body(
                                                    ResponseBody.create(
                                                            null,
                                                            recorded.readBoundedBody(10485760)))
                                            .build();
                                }
                            });
            switch (scenario.required("operation").asText()) {
                case "readFeed":
                    return client.readFeed()
                            .invoke(
                                    call,
                                    WebFeedClient.JSON.treeToValue(input, ReadFeedInput.class));
                case "discoverFeeds":
                    return client.discoverFeeds()
                            .invoke(
                                    call,
                                    WebFeedClient.JSON.treeToValue(
                                            input, DiscoverFeedsInput.class));
                case "readSitemap":
                    return client.readSitemap()
                            .invoke(
                                    call,
                                    WebFeedClient.JSON.treeToValue(input, ReadSitemapInput.class));
                case "readPageMetadata":
                    return client.readPageMetadata()
                            .invoke(
                                    call,
                                    WebFeedClient.JSON.treeToValue(
                                            input, ReadPageMetadataInput.class));
                case "readPage":
                    return client.readPage()
                            .invoke(
                                    call,
                                    WebFeedClient.JSON.treeToValue(input, ReadPageInput.class));
                default:
                    throw new AssertionError("Unexpected operation");
            }
        } finally {
            origins.remove();
        }
    }
}
