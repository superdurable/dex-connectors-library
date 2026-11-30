// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fxiaoke;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.fxiaoke.ObjectCatalog.ListObjectMetadataOperation;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Collections;
import java.util.UUID;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

@Tag("dex-dev")
class ObjectCatalogFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        HttpServer provider = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        java.util.Queue<String> paths = new java.util.concurrent.ConcurrentLinkedQueue<>();
        java.util.Set<java.util.UUID> traceIds = java.util.concurrent.ConcurrentHashMap.newKeySet();
        provider.createContext(
                "/",
                exchange -> {
                    try {
                        String path = exchange.getRequestURI().getPath();
                        int index = calls.getAndIncrement();
                        String body;
                        int status;
                        if (!exchange.getRequestMethod().equals("POST"))
                            throw new AssertionError("expected POST");
                        java.util.UUID trace =
                                java.util.UUID.fromString(
                                        exchange.getRequestURI()
                                                .getQuery()
                                                .substring("thirdTraceId=".length()));
                        if (trace.version() != 4 || !traceIds.add(trace))
                            throw new AssertionError("expected fresh UUIDv4");
                        JsonNode payload = new ObjectMapper().readTree(exchange.getRequestBody());
                        if (path.equals("/oauth2.0/token")) {
                            boolean valid =
                                    payload.path("appId").asText().equals("FSAID_123")
                                            && payload.path("appSecret")
                                                    .asText()
                                                    .equals("test-secret")
                                            && payload.path("permanentCode")
                                                    .asText()
                                                    .equals("permanent-code")
                                            && payload.path("grantType")
                                                    .asText()
                                                    .equals("app_secret");
                            String token = index == 0 ? "first" : "second";
                            paths.add("token");
                            status = valid ? 200 : 403;
                            body =
                                    "{\"accessToken\":\""
                                            + token
                                            + "\",\"ea\":\"enterprise\",\"expiresIn\":7200,\"errorCode\":0}";
                        } else {
                            boolean valid =
                                    path.equals("/cgi/crm/v2/object/list")
                                            && "enterprise"
                                                    .equals(
                                                            exchange.getRequestHeaders()
                                                                    .getFirst("X-Fs-Ea"))
                                            && "employee-123"
                                                    .equals(
                                                            exchange.getRequestHeaders()
                                                                    .getFirst("X-Fs-Userid"))
                                            && payload.isObject()
                                            && payload.size() == 0;
                            paths.add(
                                    "list "
                                            + exchange.getRequestHeaders()
                                                    .getFirst("Authorization"));
                            status = !valid ? 403 : index == 3 ? 503 : 200;
                            body =
                                    index == 1
                                            ? "{\"errorCode\":20016}"
                                            : "{\"data\":{\"objects\":[{\"describeApiName\":\"AccountObj\",\"describeDisplayName\":\"客户\",\"isActive\":false}]}}";
                        }
                        byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
                        exchange.sendResponseHeaders(status, bytes.length);
                        exchange.getResponseBody().write(bytes);
                    } finally {
                        exchange.close();
                    }
                });
        provider.start();
        try {
            String endpoint = "http://127.0.0.1:" + provider.getAddress().getPort();
            ListObjectMetadataOperation operation =
                    ObjectCatalog.fromProject(
                            exampleProject(),
                            "fxiaoke",
                            timeout -> {
                                ProviderHttpClient local =
                                        new ProviderHttpClient(
                                                timeout, AddressPolicy.PRIVATE_NETWORK_HTTP);
                                return request -> {
                                    java.net.URI uri = java.net.URI.create(request.getUrl());
                                    assertEquals(
                                            "https://open-intl.sharecrm.com",
                                            uri.getScheme() + "://" + uri.getAuthority());
                                    ProviderHttpRequest.Builder builder =
                                            ProviderHttpRequest.newBuilder(
                                                            request.getMethod(),
                                                            endpoint
                                                                    + uri.getRawPath()
                                                                    + "?"
                                                                    + uri.getRawQuery())
                                                    .body(request.getBody());
                                    request.getHeaders().forEach(builder::header);
                                    return local.send(builder.build());
                                };
                            });
            ListObjectMetadataFlow flow = new ListObjectMetadataFlow(operation);
            Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
            try (BlobCache cache =
                            BlobCache.open(new BlobCacheConfig(directory.toString(), 16L << 20));
                    Client client = new Client(registry, cache, new ClientOptions(address))) {
                FutureTask<Void> serving;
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
                    new Thread(serving, "object-metadata-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    String flowId = "java-object-metadata-" + UUID.randomUUID();
                    client.startFlow(flow, flowId, new ListObjectMetadataFlow.Request());
                    FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                    assertEquals(
                            FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                    ListObjectMetadataOutput catalog =
                            result.getSingleOutput(ListObjectMetadataOutput.class);
                    assertEquals(1, catalog.objects.size());
                    ObjectMetadata object = catalog.objects.get(0);
                    assertEquals("AccountObj", object.apiName);
                    assertEquals("客户", object.displayName);
                    assertEquals(false, object.active);
                    assertEquals(
                            java.util.Arrays.asList(
                                    "token",
                                    "list Bearer first",
                                    "token",
                                    "list Bearer second",
                                    "list Bearer second"),
                            new java.util.ArrayList<>(paths));
                }
                serving.get(30, TimeUnit.SECONDS);
            }
        } finally {
            provider.stop(0);
        }
    }

    private static LoadedProject exampleProject() throws java.io.IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("fxiaoke-users", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("app_id", "FSAID_123")
                        .put("permanent_code", "permanent-code")
                        .put("app_secret", "test-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("fxiaoke", "fxiaoke"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ObjectNode settings =
                json.createObjectNode()
                        .put("cloudHost", "open-intl.sharecrm.com")
                        .put("employeeId", "employee-123")
                        .put("timeout", "14.5s500ms")
                        .put("maxResponseBytes", 0);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "fxiaoke",
                        "fxiaoke",
                        "github.com/superdurable/dex-connectors-library/connectors/fxiaoke/go",
                        "fxiaoke",
                        settings);
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
