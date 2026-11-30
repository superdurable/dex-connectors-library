// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oceanbase;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

@Tag("dex-dev")
class OceanBaseFlowTest {

    @TempDir Path directory;

    @Test
    void retriesCompleteDigestExchange() throws Exception {
        String name = "listInstances-listed-md5";
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/oceanbase/scenarios.json");
        JsonNode scenarios=OceanBaseClient.JSON.readTree(Paths.get(fixture).toFile()).required("scenarios");
        JsonNode scenario=findScenario(scenarios,name);
        JsonNode retryScenario=findScenario(scenarios,"listInstances-sha-session");
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        com.sun.net.httpserver.HttpServer server =
                com.sun.net.httpserver.HttpServer.create(
                        new java.net.InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext(
                "/",
                request -> {
                    try {
                        int index = calls.getAndIncrement();
                        JsonNode exchange = (index<2?scenario:retryScenario).required("exchanges").required(index%2);
                        Map<String, List<String>> params = new TreeMap<>();
                        for (String pair : request.getRequestURI().getRawQuery().split("&")) {
                            String[] parts = pair.split("=", 2);
                            params.computeIfAbsent(
                                            java.net.URLDecoder.decode(parts[0], "UTF-8"),
                                            key -> new ArrayList<>())
                                    .add(java.net.URLDecoder.decode(parts[1], "UTF-8"));
                        }
                        boolean matches =
                                "GET".equals(request.getRequestMethod())
                                        && exchange.required("path")
                                                .asText()
                                                .equals(request.getRequestURI().getPath())
                                        && exchange.required("query")
                                                .equals(OceanBaseClient.JSON.valueToTree(params))
                                        && request.getRequestBody().read() == -1;
                        Iterator<Map.Entry<String, JsonNode>> headers =
                                exchange.required("requestHeaders").fields();
                        while (headers.hasNext()) {
                            Map.Entry<String, JsonNode> header = headers.next();
                            matches &=
                                    header.getValue()
                                            .required(0)
                                            .asText()
                                            .equals(
                                                    request.getRequestHeaders()
                                                            .getFirst(header.getKey()));
                        }
                        if (index % 2 == 0
                                && request.getRequestHeaders().getFirst("Authorization") != null)
                            matches = false;
                        int status =
                                matches
                                        ? (index == 1 ? 503 : exchange.required("status").asInt())
                                        : 400;
                        exchange.required("headers")
                                .fields()
                                .forEachRemaining(
                                        h ->
                                                request.getResponseHeaders()
                                                        .add(h.getKey(), h.getValue().asText()));
                        byte[] bytes =
                                exchange.required("body")
                                        .asText()
                                        .getBytes(java.nio.charset.StandardCharsets.UTF_8);
                        request.sendResponseHeaders(status, bytes.length);
                        request.getResponseBody().write(bytes);
                    } finally {
                        request.close();
                    }
                });
        server.start();
        try {
            String loopback = "http://127.0.0.1:" + server.getAddress().getPort();
            io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpClient local =
                    new io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpClient(
                            Duration.ofSeconds(5),
                            io.superdurable.dexconnectors.sdk.providerhttp.AddressPolicy
                                    .PRIVATE_NETWORK_HTTP);
            OceanBaseClient provider =
                    OceanBaseClient.fromProject(
                            exampleProject(loopback),
                            "oceanbase",
                            request -> {
                                java.net.URI uri = java.net.URI.create(request.getUrl());
                                assertEquals(
                                        "https://api-cloud-cn.oceanbase.com",
                                        uri.getScheme() + "://" + uri.getRawAuthority());
                                io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest
                                                .Builder
                                        redirected =
                                                io.superdurable.dexconnectors.sdk.providerhttp
                                                        .ProviderHttpRequest.newBuilder(
                                                        request.getMethod(),
                                                        loopback
                                                                + uri.getRawPath()
                                                                + "?"
                                                                + uri.getRawQuery());
                                request.getHeaders().forEach(redirected::header);
                                return local.send(redirected.build());
                            });
            RecordedNonce recorded = new RecordedNonce(scenario.required("randomSeed").asText());
            RecordedNonce retryNonce=new RecordedNonce(retryScenario.required("randomSeed").asText());
            byte[][] blocks={recorded.next(),recorded.next(),retryNonce.next(),retryNonce.next()};
            java.util.concurrent.atomic.AtomicInteger index =
                    new java.util.concurrent.atomic.AtomicInteger();
            ListInstancesOperation operation =
                    new ListInstancesOperation(
                            provider,
                            java.time.Instant::now,
                            () -> blocks[index.getAndIncrement()].clone());
            ListInstancesOutput output =
                    read(
                            new ListInstancesFlow(operation),
                            OceanBaseClient.JSON.treeToValue(
                                    scenario.required("input"), ListInstancesInput.class),
                            ListInstancesOutput.class);
            assertEquals(
                    scenario.required("expected").required("output"),
                    OceanBaseClient.JSON.readTree(OceanBaseClient.JSON.writeValueAsBytes(output)));
            assertEquals(4, calls.get());
        } finally {
            server.stop(0);
        }
    }

    private static JsonNode findScenario(JsonNode scenarios,String name){
        for(JsonNode row:scenarios)if(name.equals(row.path("name").asText()))return row;
        throw new AssertionError("missing scenario "+name);
    }
    private <I, O> O read(Flow<I> flow, I input, Class<O> output) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        directory.resolve("blobs").toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address))) {
            FutureTask<Void> serving;
            O value;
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
                new Thread(serving, "oceanbase-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "oceanbase-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }

    static LoadedProject exampleProject(String baseUrl) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("oceanbase-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("access_key_id", "REDACTED_OCEANBASE_ACCESS_KEY")
                        .put("access_key_secret", "REDACTED_OCEANBASE_SECRET")
                        .put("project_id", "REDACTED_PROJECT_ID");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("oceanbase", "oceanbase"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "oceanbase",
                        "oceanbase",
                        "github.com/superdurable/dex-connectors-library/connectors/oceanbase/go",
                        "oceanbase",
                        json.createObjectNode()
                                .put("site", "domestic")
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
