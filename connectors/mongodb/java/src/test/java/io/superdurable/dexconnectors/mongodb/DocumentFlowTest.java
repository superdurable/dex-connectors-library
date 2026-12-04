// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mongodb;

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
class DocumentFlowTest {

    @TempDir Path directory;

    @Test
    void runsBothQueriesThroughDexAndMongoDB() throws Exception {
        try (CollectionFixture fixture = new CollectionFixture()) {
            MongoDBClient client =
                    MongoDBClient.fromProject(exampleProject(fixture.uri), "mongodb");
            DocumentSet found =
                    read(
                            new FindDocumentsFlow(client.findDocuments()),
                            new FindDocumentsFlow.StatusRequest(fixture.name, "active"),
                            DocumentSet.class);
            assertEquals(2, found.documents.size());
            java.util.concurrent.atomic.AtomicInteger attempts =
                    new java.util.concurrent.atomic.AtomicInteger();
            MongoDBClient retrying =
                    new MongoDBClient(
                            "connector_test",
                            call -> {
                                if (attempts.getAndIncrement() == 0)
                                    throw new IOException("temporary credential outage");
                                return client.credentials.resolve(call);
                            });
            DocumentSet aggregated =
                    read(
                            new AggregateDocumentsFlow(retrying.aggregateDocuments()),
                            new AggregateDocumentsFlow.StatusRequest(fixture.name, "active"),
                            DocumentSet.class);
            assertEquals(2, attempts.get());
            assertEquals(
                    "2", aggregated.documents.get(0).path("count").path("$numberInt").textValue());
        }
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
                new Thread(serving, "mongodb-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "mongodb-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }

    static LoadedProject exampleProject(String uri) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("mongodb-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("connection_uri", uri);
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("mongodb", "mongodb"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "mongodb",
                        "mongodb",
                        "github.com/superdurable/dex-connectors-library/connectors/mongodb/go",
                        "mongodb",
                        json.createObjectNode()
                                .put("database", "connector_test")
                                .put("maxDocuments", 0)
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
