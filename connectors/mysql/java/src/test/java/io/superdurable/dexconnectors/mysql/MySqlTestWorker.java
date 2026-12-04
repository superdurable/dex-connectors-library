// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mysql;

import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dex.BlobCache;
import io.superdurable.dex.BlobCacheConfig;
import io.superdurable.dex.Client;
import io.superdurable.dex.ClientOptions;
import io.superdurable.dex.Flow;
import io.superdurable.dex.FlowResult;
import io.superdurable.dex.Registry;
import io.superdurable.dex.Worker;
import io.superdurable.dex.WorkerOptions;
import io.superdurable.dex.exceptions.LongPollTimeoutException;
import io.superdurable.dexconnectors.sdk.projectconfig.Configuration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConfigurationStore;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionConfiguration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionKey;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionStore;
import io.superdurable.dexconnectors.sdk.projectconfig.CredentialMaterial;
import io.superdurable.dexconnectors.sdk.projectconfig.InMemoryObjectStore;
import io.superdurable.dexconnectors.sdk.projectconfig.ProjectConfigurationLoader;
import io.superdurable.dexconnectors.sdk.projectconfig.Scope;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Collections;
import java.util.UUID;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

final class MySqlTestWorker {
    private MySqlTestWorker() {}

    static <Input> FlowResult run(Path directory, Flow<Input> flow, Input input) throws Exception {
        Registry registry = new Registry(Collections.singletonList(flow));
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        FutureTask<Void> serving;
        FlowResult result;
        try (BlobCache cache = BlobCache.open(new BlobCacheConfig(
                    Files.createTempDirectory(directory, "blobs-").toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address))) {
            try (Worker worker = new Worker(registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
                serving = new FutureTask<>(() -> { worker.start(); return null; });
                new Thread(serving, "mysql-java-example-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(20));
                String flowId = "mysql-java-example-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                try {
                    result = client.waitForFlow(flowId, Duration.ofSeconds(25));
                } catch (LongPollTimeoutException timeout) {
                    try {
                        client.stopFlow(flowId);
                    } catch (RuntimeException cleanup) {
                        timeout.addSuppressed(cleanup);
                    }
                    throw timeout;
                }
            }
            serving.get(20, TimeUnit.SECONDS);
        }
        return result;
    }

    static void initializeLedger() throws Exception {
        try (java.sql.Connection database = QueryRowsTest.directConnection();
                java.sql.Statement schema = database.createStatement()) {
            String fixtureSchema = new String(java.nio.file.Files.readAllBytes(
                    java.nio.file.Paths.get("../go/examples/record-refund/schema.sql")),
                    java.nio.charset.StandardCharsets.UTF_8);
            for (String statement : fixtureSchema.replaceAll("(?m)^--.*$", "").split(";")) {
                if (!statement.trim().isEmpty()) schema.execute(statement);
            }
        }
    }

    static MySqlClient fixture() throws Exception {
        return fixture(Integer.parseInt(QueryRowsTest.setting("PORT")), QueryRowsTest.setting("SSL_MODE"));
    }

    static MySqlClient fixture(int port, String sslMode) throws Exception {
        Scope scope = new Scope("mysql-java-example", "preview");
        InMemoryObjectStore storage = new InMemoryObjectStore();
        String connector = "mysql";
        String name = LookupRefundFlow.CONNECTION_NAME;
        ObjectNode settings = MySqlValues.JSON.createObjectNode()
                .put("host", QueryRowsTest.setting("HOST"))
                .put("port", port)
                .put("database", QueryRowsTest.setting("DATABASE"))
                .put("user", QueryRowsTest.setting("USER"))
                .put("sslMode", sslMode)
                .put("statementTimeout", Duration.ofSeconds(2).toNanos());
        ConnectionConfiguration connection = new ConnectionConfiguration(connector, name,
                "github.com/superdurable/dex-connectors-library/connectors/mysql/go", connector, settings);
        ConfigurationStore configurations = new ConfigurationStore(storage, scope);
        Configuration saved = configurations.writeConfiguration(0,
                Configuration.newBuilder(scope, 1).addConnection(connection).build()).getConfiguration();
        ObjectNode credential = MySqlValues.JSON.createObjectNode().put("password", QueryRowsTest.setting("PASSWORD"));
        new ConnectionStore(storage, scope).replaceCredential(new ConnectionKey(connector, name), 0,
                new CredentialMaterial(credential, null, "apiKey"));
        return MySqlClient.fromProject(ProjectConfigurationLoader.loadProjectFromObjectStore(
                storage, scope, configurations.freezeConfiguration(saved.getRevision()), null), name);
    }
}
