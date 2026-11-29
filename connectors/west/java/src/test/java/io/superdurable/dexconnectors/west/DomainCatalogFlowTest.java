// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.west;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.west.DomainCatalog.ListDomainsOperation;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Collections;
import java.util.UUID;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

@Tag("dex-dev")
class DomainCatalogFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        com.sun.net.httpserver.HttpServer server =
                com.sun.net.httpserver.HttpServer.create(
                        new java.net.InetSocketAddress("127.0.0.1", 0), 0);
        java.util.concurrent.atomic.AtomicReference<Throwable> providerFailure =
                new java.util.concurrent.atomic.AtomicReference<>();
        server.createContext(
                "/",
                exchange -> {
                    try {
                        assertEquals("GET", exchange.getRequestMethod());
                        assertEquals("/api/v2/domain/", exchange.getRequestURI().getPath());
                        String parameters = exchange.getRequestURI().getRawQuery();
                        java.util.regex.Matcher timestamp =
                                java.util.regex.Pattern.compile("&time=([0-9]+)&")
                                        .matcher(parameters);
                        org.junit.jupiter.api.Assertions.assertTrue(timestamp.find());
                        String signature =
                                new java.math.BigInteger(
                                                1,
                                                java.security.MessageDigest.getInstance("MD5")
                                                        .digest(
                                                                ("zhangsanfixture-password"
                                                                                + timestamp.group(
                                                                                        1))
                                                                        .getBytes(
                                                                                java.nio.charset
                                                                                        .StandardCharsets
                                                                                        .UTF_8)))
                                        .toString(16);
                        assertEquals(
                                "act=getdomains&limit=10&page=2&time="
                                        + timestamp.group(1)
                                        + "&token="
                                        + String.format("%32s", signature).replace(' ', '0')
                                        + "&username=zhangsan",
                                parameters);
                        assertEquals(
                                "application/json",
                                exchange.getRequestHeaders().getFirst("Accept"));
                        byte[] body =
                                "{\"result\":200,\"data\":{\"pageno\":2,\"totalpages\":3,\"total\":25,\"items\":[{\"domain\":\"例子.cn\",\"expdate\":\"2030-01-01\"}]}}"
                                        .getBytes(java.nio.charset.Charset.forName("GBK"));
                        exchange.sendResponseHeaders(
                                calls.getAndIncrement() == 0 ? 503 : 200, body.length);
                        exchange.getResponseBody().write(body);
                    } catch (Throwable error) {
                        providerFailure.compareAndSet(null, error);
                        exchange.sendResponseHeaders(400, -1);
                    } finally {
                        exchange.close();
                    }
                });
        server.start();
        try {
            ListDomainsOperation operation =
                    DomainCatalog.fromProject(
                            exampleProject("http://127.0.0.1:" + server.getAddress().getPort()),
                            "west");
            DomainCatalogWorker.DomainCatalogFlow flow =
                    new DomainCatalogWorker.DomainCatalogFlow(operation);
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
                            new FutureTask<>(() -> {
                                worker.start();
                                return null;
                            });
                    new Thread(serving, "domain-catalog-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    String flowId = "java-domain-catalog-" + UUID.randomUUID();
                    client.startFlow(flow, flowId, new DomainCatalog.ListDomainsInput(2, 10));
                    FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                    if (providerFailure.get() != null)
                        throw new AssertionError(providerFailure.get());
                    assertEquals(
                            FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                    ListDomainsOutput page = result.getSingleOutput(ListDomainsOutput.class);
                    assertEquals("例子.cn", page.domains.get(0).name);
                    assertEquals(25, page.total);
                    assertEquals(2, calls.get());
                }
                serving.get(30, TimeUnit.SECONDS);
            }
        } finally {
            server.stop(0);
        }
    }

    static LoadedProject exampleProject(String baseUrl) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("west-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("username", "zhangsan")
                        .put("api_password", "fixture-password");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("west", "west"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "west",
                        "west",
                        "github.com/superdurable/dex-connectors-library/connectors/west/go",
                        "west",
                        json.createObjectNode()
                                .put("baseUrl", baseUrl)
                                .put("timeout", 0)
                                .put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
