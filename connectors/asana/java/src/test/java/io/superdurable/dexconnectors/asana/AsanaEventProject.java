// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.*;

import io.superdurable.dexconnectors.sdk.projectconfig.*;

import java.io.IOException;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;

final class AsanaEventProject implements AutoCloseable {
    static final String CONNECTION = "asana-task-watcher";
    static final String BINDING = "project-task-changes";
    final InMemoryObjectStore objects = new InMemoryObjectStore();
    final Scope scope = new Scope("asana-watcher", "preview");
    final SnapshotRef snapshot;
    private final HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
    final BlockingQueue<HttpExchange> requests = new LinkedBlockingQueue<>();

    AsanaEventProject(Map<String, String> projects) throws IOException {
        server.createContext("/events", requests::add);
        server.start();
        try {
            ObjectNode credential =
                    AsanaClient.JSON
                            .createObjectNode()
                            .put("access_token", "private-fixture-token");
            new ConnectionStore(objects, scope)
                    .replaceCredential(
                            new ConnectionKey("asana", CONNECTION),
                            0,
                            new CredentialMaterial(credential, null, "api_key"));
            Configuration.Builder configuration =
                    Configuration.newBuilder(scope, 1)
                            .addConnection(
                                    new ConnectionConfiguration(
                                            "asana",
                                            CONNECTION,
                                            "github.com/superdurable/dex-connectors-library/connectors/asana/go",
                                            "asana",
                                            AsanaClient.JSON
                                                    .createObjectNode()
                                                    .put(
                                                            "endpoint",
                                                            "http://127.0.0.1:"
                                                                    + server.getAddress().getPort())
                                                    .put("pollInterval", 5000000000L)));
            for (Map.Entry<String, String> entry : projects.entrySet()) {
                ObjectNode binding =
                        AsanaClient.JSON
                                .createObjectNode()
                                .put("connectorId", "asana")
                                .put("connectionName", CONNECTION)
                                .put("triggerName", "taskChanged")
                                .put("bindingName", entry.getKey());
                binding.putObject("configuration")
                        .put("projectId", entry.getValue())
                        .put("workspaceId", "10")
                        .put("projectName", "Engineering");
                configuration.addTriggerBinding(binding);
            }
            ConfigurationStore configs = new ConfigurationStore(objects, scope);
            snapshot =
                    configs.freezeConfiguration(
                            configs.writeConfiguration(0, configuration.build())
                                    .getConfiguration()
                                    .getRevision());
        } catch (IOException | RuntimeException error) {
            close();
            throw error;
        }
    }

    LoadedProject open() throws IOException {
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, snapshot, null);
    }

    HttpExchange take() throws InterruptedException {
        HttpExchange exchange = requests.poll(20, TimeUnit.SECONDS);
        assertNotNull(exchange, "Waiting for GET /events");
        assertEquals("GET", exchange.getRequestMethod());
        assertEquals(
                "Bearer private-fixture-token",
                exchange.getRequestHeaders().getFirst("Authorization"));
        return exchange;
    }

    static String parameter(HttpExchange exchange, String name) {
        for (String parameter : exchange.getRequestURI().getQuery().split("&")) {
            String[] pair = parameter.split("=", 2);
            if (name.equals(pair[0])) return pair[1];
        }
        return null;
    }

    static void respond(HttpExchange exchange, int status, String raw) throws IOException {
        try {
            byte[] bytes = raw.getBytes(StandardCharsets.UTF_8);
            exchange.sendResponseHeaders(status, bytes.length);
            exchange.getResponseBody().write(bytes);
        } finally {
            exchange.close();
        }
    }

    void reply(String sync, int status, String raw) throws Exception {
        HttpExchange exchange = take();
        assertEquals("1234", parameter(exchange, "resource"));
        assertEquals(sync, parameter(exchange, "sync"));
        respond(exchange, status, raw);
    }

    static PollCursorState committed(LoadedProject project, String binding, String sync)
            throws Exception {
        PollCursorStore cursor =
                project.pollCursorStore(
                        new PollCursorKey("asana", CONNECTION, "taskChanged", binding));
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(12);
        do {
            PollCursorState state = cursor.readPollCursor().getState();
            if (state != null
                    && sync.equals(
                            AsanaClient.JSON
                                    .readTree(state.getToken())
                                    .required("sync")
                                    .textValue())) return state;
            TimeUnit.MILLISECONDS.sleep(15);
        } while (System.nanoTime() < deadline);
        throw new AssertionError("Cursor did not advance");
    }

    @Override
    public void close() {
        server.stop(0);
    }
}
