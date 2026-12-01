// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.*;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.*;

@Tag("dex-dev")
class OAuth2HttpWorkerTest {
    private static final String CONNECTION = "oauth2-http-api";
    private static final String ACCESS_TOKEN = "new-fixture-access-token";
    private static final String REFRESH_TOKEN = "new-fixture-refresh-token";
    @TempDir Path directory;

    @Test
    void renewsCredentialsRetriesDeferralsAndStopsAfterAnUnconfirmedPost() throws Exception {
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        AtomicInteger refreshCalls = new AtomicInteger();
        AtomicInteger apiCalls = new AtomicInteger();
        AtomicInteger redirectsFollowed = new AtomicInteger();
        AtomicInteger deferredPosts = new AtomicInteger();
        AtomicInteger unconfirmedPosts = new AtomicInteger();
        AtomicInteger rejectedPosts = new AtomicInteger();
        List<String> postBodies = Collections.synchronizedList(new ArrayList<>());
        AtomicReference<String> refreshBody = new AtomicReference<>();
        List<String> apiAuthorization = Collections.synchronizedList(new ArrayList<>());
        server.createContext(
                "/token",
                request -> {
                    refreshCalls.incrementAndGet();
                    refreshBody.set(readRequest(request));
                    reply(
                            request,
                            200,
                            "{\"access_token\":\""
                                    + ACCESS_TOKEN
                                    + "\",\"expires_in\":3600,\"token_type\":\"Bearer\",\"refresh_token\":\""
                                    + REFRESH_TOKEN
                                    + "\"}");
                });
        server.createContext(
                "/api/profile",
                request -> {
                    int attempt = apiCalls.incrementAndGet();
                    apiAuthorization.add(request.getRequestHeaders().getFirst("Authorization"));
                    reply(
                            request,
                            attempt == 1 ? 503 : 200,
                            attempt == 1
                                    ? "{}"
                                    : "{\"name\":\"Ada\",\"echo\":\"" + ACCESS_TOKEN + "\"}");
                });
        server.createContext(
                "/api/redirect",
                request -> {
                    request.getResponseHeaders().set("Location", "/api/redirect-target");
                    reply(request, 302, "{}");
                });
        server.createContext(
                "/api/redirect-target",
                request -> {
                    redirectsFollowed.incrementAndGet();
                    reply(request, 200, "{}");
                });
        server.createContext(
                "/api/order",
                request -> {
                    postBodies.add(readRequest(request));
                    int attempt = deferredPosts.incrementAndGet();
                    reply(
                            request,
                            attempt == 1 ? 503 : 201,
                            attempt == 1 ? "{}" : "{\"id\":\"fixture-order\"}");
                });
        server.createContext(
                "/api/order-unconfirmed",
                request -> {
                    postBodies.add(readRequest(request));
                    unconfirmedPosts.incrementAndGet();
                    reply(request, 500, "{}");
                });
        server.createContext(
                "/api/order-rejected",
                request -> {
                    readRequest(request);
                    rejectedPosts.incrementAndGet();
                    reply(request, 401, "{}");
                });
        server.createContext("/api/profile-rejected", request -> reply(request, 401, "{}"));
        server.start();
        try {
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            LoadedProject project = project(origin);
            OAuth2HttpClient connector = OAuth2HttpClient.fromProject(project, CONNECTION);
            SendRequestFlow flow = new SendRequestFlow(connector.sendRequest());
            PostNonIdempotentFlow postFlow =
                    new PostNonIdempotentFlow(connector.postNonIdempotent());
            Registry registry = new Registry(Arrays.<Flow<?>>asList(flow, postFlow));
            String address =
                    System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
            FutureTask<Void> serving;
            try (BlobCache cache =
                            BlobCache.open(
                                    new BlobCacheConfig(
                                            directory.resolve("blobs").toString(), 16L << 20));
                    Client client = new Client(registry, cache, new ClientOptions(address))) {
                try (Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
                    serving =
                            new FutureTask<>(
                                    () -> {
                                        worker.start();
                                        return null;
                                    });
                    new Thread(serving, "oauth2-http-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    FlowResult result = invoke(client, flow, "/profile");
                    assertEquals(
                            FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                    SendRequestOutput output = result.getSingleOutput(SendRequestOutput.class);
                    assertEquals(200, output.statusCode);
                    assertEquals("{\"name\":\"Ada\",\"echo\":\"[REDACTED]\"}", output.body);
                    assertEquals("application/json", output.contentType);
                    FlowResult redirect = invoke(client, flow, "/redirect");
                    assertEquals(FlowStatus.FAILED, redirect.getStatus());
                    assertTrue(
                            String.valueOf(redirect.getErrorMessage()).contains("rejected"),
                            redirect.getErrorMessage());
                    verifyFailedBranch(invoke(client, flow, "/profile-rejected"), "rejected");
                    FlowResult posted =
                            invokePost(client, postFlow, "/order", "{\"item\":\"fixture\"}");
                    assertEquals(
                            FlowStatus.COMPLETED, posted.getStatus(), posted.getErrorMessage());
                    SendRequestOutput postResult = posted.getSingleOutput(SendRequestOutput.class);
                    assertEquals(201, postResult.statusCode);
                    assertEquals("{\"id\":\"fixture-order\"}", postResult.body);
                    verifyFailedBranch(
                            invokePost(client, postFlow, "/order-unconfirmed", "{}"), "uncertain");
                    verifyFailedBranch(
                            invokePost(client, postFlow, "/order-rejected", "{}"), "rejected");
                }
                serving.get(30, TimeUnit.SECONDS);
            }
            assertEquals(1, refreshCalls.get());
            assertEquals(
                    new HashSet<>(
                            Arrays.asList(
                                    "grant_type=refresh_token",
                                    "refresh_token=old-refresh",
                                    "client_id=fixture-id",
                                    "client_secret=fixture-secret")),
                    new HashSet<>(Arrays.asList(refreshBody.get().split("&"))));
            assertEquals(2, apiCalls.get());
            assertEquals(
                    Arrays.asList("Bearer " + ACCESS_TOKEN, "Bearer " + ACCESS_TOKEN),
                    apiAuthorization);
            assertEquals(2, deferredPosts.get());
            assertEquals(1, unconfirmedPosts.get());
            assertEquals(1, rejectedPosts.get());
            assertEquals(
                    Arrays.asList("{\"item\":\"fixture\"}", "{\"item\":\"fixture\"}", "{}"),
                    postBodies);
            assertEquals(0, redirectsFollowed.get());
            ObjectNode stored =
                    project.getConnections()
                            .readCredentialMaterial(new ConnectionKey("oauth2-http", CONNECTION))
                            .getMaterial()
                            .getCredentials();
            assertEquals(ACCESS_TOKEN, stored.required("access_token").asText());
            assertEquals(REFRESH_TOKEN, stored.required("refresh_token").asText());
        } finally {
            server.stop(0);
        }
    }

    private static FlowResult invokePost(
            Client client, PostNonIdempotentFlow flow, String path, String body) throws Exception {
        String id = "oauth2-http-post-" + UUID.randomUUID();
        PostNonIdempotentFlow.Request input = new PostNonIdempotentFlow.Request();
        input.path = path;
        input.body = body;
        client.startFlow(flow, id, input);
        return client.waitForFlow(id, Duration.ofSeconds(40));
    }

    private static void verifyFailedBranch(FlowResult result, String branch) {
        assertEquals(FlowStatus.FAILED, result.getStatus(), result.getErrorMessage());
        assertTrue(
                String.valueOf(result.getErrorMessage()).contains(branch),
                result.getErrorMessage());
    }

    private static FlowResult invoke(Client client, SendRequestFlow flow, String path)
            throws Exception {
        String id = "oauth2-http-" + UUID.randomUUID();
        SendRequestFlow.Request input = new SendRequestFlow.Request();
        input.path = path;
        client.startFlow(flow, id, input);
        return client.waitForFlow(id, Duration.ofSeconds(40));
    }

    private static void reply(HttpExchange exchange, int status, String body) throws IOException {
        byte[] response = body.getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type", "application/json");
        exchange.sendResponseHeaders(status, response.length);
        try (OutputStream output = exchange.getResponseBody()) {
            output.write(response);
        } finally {
            exchange.close();
        }
    }

    private static String readRequest(HttpExchange exchange) throws IOException {
        try (InputStream body = exchange.getRequestBody();
                ByteArrayOutputStream output = new ByteArrayOutputStream()) {
            byte[] buffer = new byte[256];
            int count;
            while ((count = body.read(buffer)) != -1) output.write(buffer, 0, count);
            return new String(output.toByteArray(), StandardCharsets.UTF_8);
        }
    }

    private static LoadedProject project(String origin) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("oauth2-http-example", "preview");
        ObjectNode credential =
                OAuth2HttpClient.JSON
                        .createObjectNode()
                        .put("oauth_client_id", "fixture-id")
                        .put("oauth_client_secret", "fixture-secret")
                        .put("access_token", "expired-fixture-token")
                        .put("refresh_token", "old-refresh");
        new ConnectionStore(objects, scope)
                .replaceCredential(
                        new ConnectionKey("oauth2-http", CONNECTION),
                        0,
                        new CredentialMaterial(
                                credential,
                                Rfc3339NanoTimestamp.fromInstant(Instant.now().minusSeconds(60)),
                                "oauth2"));
        ObjectNode settings =
                OAuth2HttpClient.JSON
                        .createObjectNode()
                        .put("authorizationEndpoint", origin + "/authorize")
                        .put("tokenEndpoint", origin + "/token")
                        .put("apiBaseUrl", origin + "/api")
                        .put("requestTimeout", "4s");
        settings.putArray("scopes").add("profile");
        ConnectionConfiguration connection =
                new ConnectionConfiguration(
                        "oauth2-http",
                        CONNECTION,
                        "github.com/superdurable/dex-connectors-library/connectors/superdurable/oauth2-http/go",
                        "oauth2-http",
                        settings);
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        Configuration saved =
                configs.writeConfiguration(
                                0,
                                Configuration.newBuilder(scope, 1)
                                        .addConnection(connection)
                                        .build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(saved.getRevision()), null);
    }
}
