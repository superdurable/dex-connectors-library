// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.aweber;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.aweber.AccountDirectory.ListAccountsOperation;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Collections;
import java.util.UUID;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

@Tag("dex-dev")
class AccountDirectoryFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        AtomicInteger grants = new AtomicInteger();
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("test-project", "preview");
        ConnectionKey key = new ConnectionKey("aweber", "aweber");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        ObjectNode material =
                new ObjectMapper()
                        .createObjectNode()
                        .put("oauth_client_id", "synthetic-client-id")
                        .put("oauth_client_secret", "synthetic-client-secret")
                        .put("access_token", "expired-token")
                        .put("refresh_token", "synthetic-refresh-token");
        connections.replaceCredential(key, 0, new CredentialMaterial(material, null, "oauth2"));
        ConfigurationStore configurations = new ConfigurationStore(objects, scope);
        configurations.writeConfiguration(
                0,
                Configuration.newBuilder(scope, 1)
                        .addConnection(
                                new ConnectionConfiguration(
                                        "aweber", "aweber", "example", "aweber", null))
                        .build());
        LoadedProject project =
                ProjectConfigurationLoader.loadProjectFromObjectStore(
                        objects, scope, configurations.freezeConfiguration(1), null);
        ListAccountsOperation operation =
                new ListAccountsOperation(
                        AWeberCredentials.fromProject(project, "aweber"),
                        "https://api.aweber.com",
                        request -> {
                            if (request.getUrl().equals("https://auth.aweber.com/oauth2/token")) {
                                assertEquals(0, grants.getAndIncrement());
                                String payload =
                                        "{\"access_token\":\"test-aweber-token\",\"refresh_token\":\"rotated-refresh\",\"token_type\":\"Bearer\",\"scope\":\"account.read\",\"expires_in\":3600}";
                                return ProviderHttpResponse.buffered(
                                        200,
                                        ProviderHttpHeaders.EMPTY,
                                        payload.getBytes(StandardCharsets.UTF_8));
                            }
                            int index = calls.getAndIncrement();
                            assertEquals(
                                    "https://api.aweber.com/1.0/accounts?ws.size=3&ws.start=2",
                                    request.getUrl());
                            assertEquals(
                                    "Bearer test-aweber-token",
                                    request.getHeaders().get("Authorization"));
                            String body =
                                    "{\"entries\":[{\"id\":123,\"company\":\"Example"
                                        + " Company\",\"analytics_src\":\"discard-me\"}],\"start\":2,\"total_size\":3}";
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20);
        AccountDirectoryWorker.AccountDirectoryFlow flow =
                new AccountDirectoryWorker.AccountDirectoryFlow(operation);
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
                new Thread(serving, "account-directory-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "java-account-directory-" + UUID.randomUUID();
                client.startFlow(flow, flowId, new AccountDirectory.ListAccountsInput(2, 3));
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                AccountsPage page = result.getSingleOutput(AccountsPage.class);
                com.fasterxml.jackson.databind.ObjectMapper json =
                        new com.fasterxml.jackson.databind.ObjectMapper();
                assertEquals(
                        json.readTree(
                                "{\"accounts\": [{\"company\": \"Example Company\", \"id\":"
                                        + " \"123\"}], \"limit\": 3, \"offset\": 2, \"total\": 3}"),
                        json.readTree(json.writeValueAsBytes(page)));
                assertEquals(2, calls.get());
                assertEquals(1, grants.get());
                ObjectNode stored =
                        connections.readCredentialMaterial(key).getMaterial().getCredentials();
                assertEquals("rotated-refresh", stored.path("refresh_token").asText());
                assertEquals("test-aweber-token", stored.path("access_token").asText());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
