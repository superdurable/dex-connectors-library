// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

@Tag("dex-dev")
class ResendFlowTest {
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void readsRetryAndReturnProjectedRecords(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/resend/scenarios.json");
        Map<String, JsonNode> cases = new HashMap<>();
        Map<String, JsonNode> replies = new HashMap<>();
        for (JsonNode row : JSON.readTree(Paths.get(fixture).toFile()).get("scenarios")) {
            String op = row.get("operation").asText();
            if (row.get("name").asText().equals(op + "-success")) {
                cases.put(op, row);
            }
        }
        Map<String, Integer> attempts = new ConcurrentHashMap<>();
        for (String operation :
                Arrays.asList(
                        "getEmail",
                        "listEmails",
                        "getContact",
                        "listContacts",
                        "getDomain",
                        "listDomains",
                        "getSegment",
                        "listSegments",
                        "getTopic",
                        "listTopics",
                        "getBroadcast",
                        "listBroadcasts")) {
            JsonNode exchange = cases.get(operation).get("exchanges").get(0);
            String path = exchange.get("path").asText();
            if (exchange.has("query"))
                path +=
                        "?after="
                                + exchange.at("/query/after/0").asText()
                                + "&limit="
                                + exchange.at("/query/limit/0").asText();
            replies.put(path, exchange);
        }
        HttpServer provider = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        provider.createContext(
                "/",
                exchange -> {
                    try {
                        String path = exchange.getRequestURI().toASCIIString();
                        JsonNode reply = replies.get(path);
                        if (reply == null
                                || !"GET".equals(exchange.getRequestMethod())
                                || !"Bearer test-secret-token"
                                        .equals(
                                                exchange.getRequestHeaders()
                                                        .getFirst("Authorization"))) {
                            exchange.sendResponseHeaders(400, -1);
                            return;
                        }
                        byte[] body = reply.get("body").asText().getBytes(StandardCharsets.UTF_8);
                        exchange.sendResponseHeaders(
                                attempts.merge(path, 1, Integer::sum) == 1 ? 503 : 200,
                                body.length);
                        exchange.getResponseBody().write(body);
                    } finally {
                        exchange.close();
                    }
                });
        provider.start();
        try {
            ResendClient client =
                    ResendClient.fromProject(
                            exampleProject("http://127.0.0.1:" + provider.getAddress().getPort()),
                            "resend");
            java.util.List<Flow<?>> flows = ResendWorker.flows(client);
            Registry registry = new Registry(flows);
            Map<Class<?>, Flow<?>> byType = new HashMap<>();
            for (Flow<?> flow : flows) byType.put(flow.getClass(), flow);
            try (BlobCache cache =
                            BlobCache.open(new BlobCacheConfig(directory.toString(), 16L << 20));
                    Client dex = new Client(registry, cache, new ClientOptions(address))) {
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
                    new Thread(serving, "resend-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    verify(
                            dex,
                            GetEmailFlow.class.cast(byType.get(GetEmailFlow.class)),
                            cases.get("getEmail"),
                            GetEmailInput.class,
                            Email.class);
                    verify(
                            dex,
                            ListEmailsFlow.class.cast(byType.get(ListEmailsFlow.class)),
                            cases.get("listEmails"),
                            ListEmailsInput.class,
                            EmailPage.class);
                    verify(
                            dex,
                            GetContactFlow.class.cast(byType.get(GetContactFlow.class)),
                            cases.get("getContact"),
                            GetContactInput.class,
                            Contact.class);
                    verify(
                            dex,
                            ListContactsFlow.class.cast(byType.get(ListContactsFlow.class)),
                            cases.get("listContacts"),
                            ListContactsInput.class,
                            ContactPage.class);
                    verify(
                            dex,
                            GetDomainFlow.class.cast(byType.get(GetDomainFlow.class)),
                            cases.get("getDomain"),
                            GetDomainInput.class,
                            Domain.class);
                    verify(
                            dex,
                            ListDomainsFlow.class.cast(byType.get(ListDomainsFlow.class)),
                            cases.get("listDomains"),
                            ListDomainsInput.class,
                            DomainPage.class);
                    verify(
                            dex,
                            GetSegmentFlow.class.cast(byType.get(GetSegmentFlow.class)),
                            cases.get("getSegment"),
                            GetSegmentInput.class,
                            Segment.class);
                    verify(
                            dex,
                            ListSegmentsFlow.class.cast(byType.get(ListSegmentsFlow.class)),
                            cases.get("listSegments"),
                            ListSegmentsInput.class,
                            SegmentPage.class);
                    verify(
                            dex,
                            GetTopicFlow.class.cast(byType.get(GetTopicFlow.class)),
                            cases.get("getTopic"),
                            GetTopicInput.class,
                            Topic.class);
                    verify(
                            dex,
                            ListTopicsFlow.class.cast(byType.get(ListTopicsFlow.class)),
                            cases.get("listTopics"),
                            ListTopicsInput.class,
                            TopicPage.class);
                    verify(
                            dex,
                            GetBroadcastFlow.class.cast(byType.get(GetBroadcastFlow.class)),
                            cases.get("getBroadcast"),
                            GetBroadcastInput.class,
                            Broadcast.class);
                    verify(
                            dex,
                            ListBroadcastsFlow.class.cast(byType.get(ListBroadcastsFlow.class)),
                            cases.get("listBroadcasts"),
                            ListBroadcastsInput.class,
                            BroadcastPage.class);
                }
                serving.get(30, TimeUnit.SECONDS);
            }
            assertEquals(replies.keySet(), attempts.keySet());
            attempts.forEach((path, count) -> assertEquals(2, count.intValue(), path));
        } finally {
            provider.stop(0);
        }
    }

    private static <I, O> void verify(
            Client dex, Flow<I> flow, JsonNode row, Class<I> input, Class<O> output)
            throws Exception {
        String id = "resend-" + UUID.randomUUID();
        dex.startFlow(flow, id, JSON.treeToValue(row.get("input"), input));
        FlowResult result = dex.waitForFlow(id, Duration.ofSeconds(30));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        assertEquals(row.at("/expected/output"), JSON.valueToTree(result.getSingleOutput(output)));
    }

    private static LoadedProject exampleProject(String endpoint) throws java.io.IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("resend-profile", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("api_key", "test-secret-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("resend", "resend"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ObjectNode settings =
                json.createObjectNode()
                        .put("baseUrl", endpoint)
                        .put("timeout", 0)
                        .put("maxResponseBytes", 0);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "resend",
                        "resend",
                        "github.com/superdurable/dex-connectors-library/connectors/resend/go",
                        "resend",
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
