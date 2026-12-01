// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dex.BlobCache;
import io.superdurable.dex.BlobCacheConfig;
import io.superdurable.dex.Client;
import io.superdurable.dex.ClientOptions;
import io.superdurable.dex.FlowResult;
import io.superdurable.dex.FlowStatus;
import io.superdurable.dex.Registry;
import io.superdurable.dex.Worker;
import io.superdurable.dex.WorkerOptions;
import io.superdurable.dexconnectors.sdk.projectconfig.Configuration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConfigurationStore;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionConfiguration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionKey;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionStore;
import io.superdurable.dexconnectors.sdk.projectconfig.CredentialMaterial;
import io.superdurable.dexconnectors.sdk.projectconfig.InMemoryObjectStore;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.projectconfig.ProjectConfigurationLoader;
import io.superdurable.dexconnectors.sdk.projectconfig.Scope;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Collections;
import java.util.UUID;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import static org.junit.jupiter.api.Assertions.*;

final class LookupRefundWorkerTest {
    @TempDir Path directory;

    @Tag("dex-dev")
    @Test void runsConfiguredRefundQueryThroughDex() throws Exception {
        PostgreSqlClient postgres = PostgreSqlClient.fromProject(fixtureProject(), LookupRefundFlow.CONNECTION_NAME);
        LookupRefundFlow flow = new LookupRefundFlow(postgres.queryRows());
        Registry registry = new Registry(Collections.singletonList(flow));
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        FutureTask<Void> serving;
        try (BlobCache cache = BlobCache.open(new BlobCacheConfig(directory.resolve("blobs").toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address))) {
            try (Worker worker = new Worker(registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
                serving = new FutureTask<>(() -> { worker.start(); return null; });
                new Thread(serving, "postgresql-java-lookup-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(20));
                String flowId = "postgresql-java-lookup-" + UUID.randomUUID();
                client.startFlow(flow, flowId, new LookupRefundFlow.Lookup("dex-java-fixture"));
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(25));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                RowSet output = result.getSingleOutput(RowSet.class);
                assertEquals(1, output.rows.size());
                assertEquals("17.30", output.rows.get(0).get("amount_usd").textValue());
                assertTrue(output.rows.get(0).get("refund_id").isTextual());
                assertEquals("numeric", output.columns.get(1).typeName);
            }
            serving.get(20, TimeUnit.SECONDS);
        }
    }

    private static LoadedProject fixtureProject() throws Exception {
        Scope scope = new Scope("postgresql-java-example", "preview");
        InMemoryObjectStore storage = new InMemoryObjectStore();
        String connector = "postgresql";
        String name = LookupRefundFlow.CONNECTION_NAME;
        ObjectNode settings = PostgreSqlValues.JSON.createObjectNode()
                .put("host", QueryRowsTest.setting("HOST"))
                .put("port", Integer.parseInt(QueryRowsTest.setting("PORT")))
                .put("database", QueryRowsTest.setting("DATABASE"))
                .put("user", QueryRowsTest.setting("USER"))
                .put("sslMode", QueryRowsTest.setting("SSL_MODE"))
                .put("statementTimeout", Duration.ofSeconds(2).toNanos());
        ConnectionConfiguration connection = new ConnectionConfiguration(connector, name,
                "github.com/superdurable/dex-connectors-library/connectors/postgresql/go", connector, settings);
        ConfigurationStore configurations = new ConfigurationStore(storage, scope);
        Configuration saved = configurations.writeConfiguration(0,
                Configuration.newBuilder(scope, 1).addConnection(connection).build()).getConfiguration();
        ObjectNode credential = PostgreSqlValues.JSON.createObjectNode().put("password", QueryRowsTest.setting("PASSWORD"));
        new ConnectionStore(storage, scope).replaceCredential(new ConnectionKey(connector, name), 0,
                new CredentialMaterial(credential, null, "apiKey"));
        return ProjectConfigurationLoader.loadProjectFromObjectStore(storage, scope,
                configurations.freezeConfiguration(saved.getRevision()), null);
    }
}
