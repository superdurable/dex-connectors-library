// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;

@Tag("dex-dev")
class HootsuiteWorkerTest {
    @TempDir Path directory;

    @Test
    void refreshesOnceAndAllQueriesRetryAndReturnRecordedMetadata() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/hootsuite/scenarios.json");
        Map<String, JsonNode> rows = new LinkedHashMap<>();
        for (JsonNode row :
                HootsuiteClient.JSON.readTree(Paths.get(fixture).toFile()).required("scenarios")) {
            String op = row.required("operation").asText(),
                    branch = row.required("expected").required("branch").asText();
            if (branch.equals("found") || branch.equals("listed")) {
                rows.putIfAbsent(op, row);
            }
        }
        assertEquals(3, rows.size());
        RecordedCatalog catalog = new RecordedCatalog(rows);
        LoadedProject project = project();
        HootsuiteClient provider = HootsuiteClient.fromProject(project, "hootsuite", catalog);
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        List<Flow<?>> flows = HootsuiteWorker.flows(provider);
        Registry registry = new Registry(flows);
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
                new Thread(serving, "hootsuite-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                check(
                        client,
                        registered(flows, GetMessageFlow.class),
                        GetMessageFlow.Request.class,
                        rows.get("getMessage"),
                        OutboundMessage.class);
                check(
                        client,
                        registered(flows, ListScheduledPostsFlow.class),
                        ListScheduledPostsFlow.Request.class,
                        rows.get("listScheduledPosts"),
                        ScheduledPostsPage.class);
                check(
                        client,
                        registered(flows, ListSocialProfilesFlow.class),
                        ListSocialProfilesFlow.Request.class,
                        rows.get("listSocialProfiles"),
                        SocialProfilesPage.class);
            }
            serving.get(30, TimeUnit.SECONDS);
        }
        assertEquals(6, catalog.requests);
        assertEquals(1, catalog.refreshRequests);
        ObjectNode stored =
                project.getConnections()
                        .readCredentialMaterial(new ConnectionKey("hootsuite", "hootsuite"))
                        .getMaterial()
                        .getCredentials();
        assertEquals("test-hootsuite-token", stored.required("access_token").asText());
        assertEquals("rotated-example-refresh", stored.required("refresh_token").asText());
    }

    private static <F extends Flow<?>> F registered(List<Flow<?>> flows, Class<F> type) {
        return flows.stream()
                .filter(type::isInstance)
                .map(type::cast)
                .findFirst()
                .orElseThrow(AssertionError::new);
    }

    private static <I, O> void check(
            Client client, Flow<I> flow, Class<I> input, JsonNode row, Class<O> output)
            throws Exception {
        String id = "hootsuite-" + UUID.randomUUID();
        client.startFlow(flow, id, HootsuiteClient.JSON.treeToValue(row.required("input"), input));
        FlowResult result = client.waitForFlow(id, Duration.ofSeconds(40));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        JsonNode metadata =
                HootsuiteClient.JSON.readTree(
                        HootsuiteClient.JSON.writeValueAsBytes(result.getSingleOutput(output)));
        assertEquals(row.required("expected").required("output"), metadata);
    }

    private static final class RecordedCatalog implements ProviderHttpTransport {
        final Map<String, JsonNode> responses = new HashMap<>();
        final Set<String> attempted = new HashSet<>();
        int requests;
        int refreshRequests;

        RecordedCatalog(Map<String, JsonNode> rows) {
            for (JsonNode row : rows.values()) {
                JsonNode exchange = row.required("exchanges").get(0);
                Map<String, List<String>> params = new HashMap<>();
                exchange.path("query")
                        .fields()
                        .forEachRemaining(
                                field ->
                                        params.put(
                                                field.getKey(),
                                                Collections.singletonList(
                                                        field.getValue().get(0).asText())));
                String query = ProviderHttp.encodeQueryValues(params);
                responses.put(
                        "https://platform.hootsuite.com"
                                + exchange.required("path").asText()
                                + (query.isEmpty() ? "" : "?" + query),
                        exchange);
            }
        }

        public synchronized ProviderHttpResponse send(ProviderHttpRequest request)
                throws java.io.IOException {
            if ("https://platform.hootsuite.com/oauth2/token".equals(request.getUrl())) {
                refreshRequests++;
                assertEquals("POST", request.getMethod());
                assertEquals(
                        "grant_type=refresh_token&refresh_token=example-refresh",
                        new String(request.getBody(), StandardCharsets.UTF_8));
                ObjectNode replacement =
                        HootsuiteClient.JSON
                                .createObjectNode()
                                .put("access_token", "test-hootsuite-token")
                                .put("refresh_token", "rotated-example-refresh")
                                .put("expires_in", 3600)
                                .put("token_type", "Bearer");
                return ProviderHttpResponse.buffered(
                        200, null, HootsuiteClient.JSON.writeValueAsBytes(replacement));
            }
            requests++;
            assertEquals("GET", request.getMethod());
            assertEquals("Bearer test-hootsuite-token", request.getHeaders().get("Authorization"));
            JsonNode exchange = responses.get(request.getUrl());
            assertNotNull(exchange, request.getUrl());
            if (attempted.add(request.getUrl())) {
                return ProviderHttpResponse.buffered(503, null, new byte[0]);
            }
            return ProviderHttpResponse.buffered(
                    200, null, exchange.required("body").asText().getBytes(StandardCharsets.UTF_8));
        }
    }

    static LoadedProject project() throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("hootsuite-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("access_token", "expired-example-token")
                        .put("oauth_client_id", "example-id")
                        .put("oauth_client_secret", "example-secret")
                        .put("refresh_token", "example-refresh");
        new ConnectionStore(objects, scope)
                .replaceCredential(
                        new ConnectionKey("hootsuite", "hootsuite"),
                        0,
                        new CredentialMaterial(
                                credentials,
                                io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp.fromInstant(
                                        java.time.Instant.now().minusSeconds(60)),
                                "oauth2"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "hootsuite",
                        "hootsuite",
                        "github.com/superdurable/dex-connectors-library/connectors/hootsuite/go",
                        "hootsuite",
                        json.createObjectNode()
                                .put("timeout", "14.5s500ms")
                                .put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
