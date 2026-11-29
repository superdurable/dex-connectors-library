// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.taosdata;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

@Tag("dex-dev")
class MetadataFlowTest {

    @TempDir Path directory;

    @Test
    void retriesFixedMetadataQueryThroughDex() throws Exception {
        java.util.List<String> urls = Collections.synchronizedList(new ArrayList<>());
        java.util.List<String> statements = Collections.synchronizedList(new ArrayList<>());
        java.util.concurrent.atomic.AtomicInteger lookups =
                new java.util.concurrent.atomic.AtomicInteger();
        TDengineClient client =
                new TDengineClient(
                        call ->
                                new Credentials(
                                        new io.superdurable.dexconnectors.sdk.SecretString(
                                                "https://gw.us-central-1.gcp.cloud.tdengine.com"),
                                        new io.superdurable.dexconnectors.sdk.SecretString(
                                                "sample+token-" + lookups.incrementAndGet())),
                        request -> {
                            urls.add(request.getUrl());
                            statements.add(
                                    new String(
                                            request.getBody(),
                                            java.nio.charset.StandardCharsets.UTF_8));
                            assertEquals("POST", request.getMethod());
                            assertEquals("text/plain", request.getHeaders().get("Content-Type"));
                            return io.superdurable.dexconnectors.sdk.providerhttp
                                    .ProviderHttpResponse.buffered(
                                    urls.size() == 1 ? 503 : 200,
                                    new io.superdurable.dexconnectors.sdk.providerhttp
                                            .ProviderHttpHeaders(Collections.emptyMap()),
                                    "{\"rows\":1,\"column_meta\":[[\"name\"],[\"ntables\"],[\"status\"]],\"data\":[[\"analytics\",3,\"ready\"]]}"
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        },
                        1048576);
        ListDatabasesOutput output =
                read(
                        new ListDatabasesFlow(client.listDatabases()),
                        new ListDatabasesFlow.DatabaseCatalogRequest(),
                        ListDatabasesOutput.class);
        assertEquals(1, output.databases.size());
        assertEquals("analytics", output.databases.get(0).name);
        assertEquals(3, output.databases.get(0).tableCount);
        assertEquals("ready", output.databases.get(0).status);
        assertEquals(
                Arrays.asList(
                        "https://gw.us-central-1.gcp.cloud.tdengine.com/rest/sql?token=sample%2Btoken-1",
                        "https://gw.us-central-1.gcp.cloud.tdengine.com/rest/sql?token=sample%2Btoken-2"),
                urls);
        assertEquals(
                Collections.nCopies(
                        2, "select name, ntables, status from information_schema.ins_databases;"),
                statements);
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
                        new FutureTask<>(() -> {
                            worker.start();
                            return null;
                        });
                new Thread(serving, "taosdata-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "taosdata-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }
}
