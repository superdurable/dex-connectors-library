// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.TriggerContext;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.net.*;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;

@Tag("dex-dev")
class RequestReceivedFlowTest {
    @TempDir Path directory;
    private static final String CONNECTION = "webhook-form", BINDING = "form-submission-received";

    private LoadedProject project() throws Exception {
        Scope scope = new Scope("webhook-test", "preview");
        InMemoryObjectStore store = new InMemoryObjectStore();
        ObjectNode credential =
                WebhookClient.JSON.createObjectNode().put("signing_secret", "fixture-only");
        new ConnectionStore(store, scope)
                .replaceCredential(
                        new ConnectionKey("webhook", CONNECTION),
                        0,
                        new CredentialMaterial(credential, null, "api_key"));
        ObjectNode binding =
                WebhookClient.JSON
                        .createObjectNode()
                        .put("connectorId", "webhook")
                        .put("connectionName", CONNECTION)
                        .put("triggerName", "requestReceived")
                        .put("bindingName", BINDING);
        binding.putObject("configuration")
                .put("matchPointer", "/type")
                .putArray("matchValues")
                .add("submitted");
        Configuration.Builder builder =
                Configuration.newBuilder(scope, 1)
                        .addConnection(
                                new ConnectionConfiguration(
                                        "webhook",
                                        CONNECTION,
                                        "github.com/superdurable/dex-connectors-library/connectors/superdurable/webhook/go",
                                        "webhook",
                                        WebhookClient.JSON
                                                .createObjectNode()
                                                .put("verification", "sharedToken")
                                                .put("eventIdHeader", "X-ID")));
        builder.addTriggerBinding(binding);
        ConfigurationStore configs = new ConfigurationStore(store, scope);
        SnapshotRef ref =
                configs.freezeConfiguration(
                        configs.writeConfiguration(0, builder.build())
                                .getConfiguration()
                                .getRevision());
        return ProjectConfigurationLoader.loadProjectFromObjectStore(store, scope, ref, null);
    }

    private int post(URL url, String id, String type) throws Exception {
        HttpURLConnection c = (HttpURLConnection) url.openConnection();
        try {
            c.setConnectTimeout(5000);
            c.setReadTimeout(5000);
            c.setRequestMethod("POST");
            c.setDoOutput(true);
            c.setRequestProperty("Content-Type", "application/json");
            c.setRequestProperty("X-ID", id);
            c.setRequestProperty("X-Webhook-Token", "fixture-only");
            try (java.io.OutputStream out = c.getOutputStream()) {
                out.write(
                        ("{\"type\":\"" + type + "\"}")
                                .getBytes(java.nio.charset.StandardCharsets.UTF_8));
            }
            return c.getResponseCode();
        } finally {
            c.disconnect();
        }
    }

    @Test
    void routesAcceptedRequestsThroughDex() throws Exception {
        LoadedProject project = project();
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        TriggerContext context = new TriggerContext();
        FutureTask<Void> running =
                new FutureTask<>(
                        () -> {
                            RequestReceivedFlow.serve(
                                    project, context, directory.resolve("worker"), server);
                            return null;
                        });
        new Thread(running, "webhook-example-test").start();
        URL url =
                new URL(
                        "http://127.0.0.1:"
                                + server.getAddress().getPort()
                                + "/webhooks/form-submission");
        String id = UUID.randomUUID().toString();
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        directory.resolve("client").toString(), 16L << 20));
                Client client =
                        new Client(
                                new Registry(
                                        Collections.<Flow<?>>singletonList(
                                                new RequestReceivedFlow())),
                                cache,
                                new ClientOptions(
                                        System.getenv()
                                                .getOrDefault(
                                                        "DEX_FLOW_SERVICE_ADDRESS",
                                                        "127.0.0.1:8801")))) {
            long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(15);
            while (true) {
                int status = post(url, id, "ignored");
                if (status == 200) break;
                assertEquals(503, status);
                assertTrue(System.nanoTime() < deadline);
                Thread.yield();
            }
            assertEquals(200, post(url, id, "submitted"));
            assertEquals(200, post(url, id, "submitted"));
            FlowResult result =
                    client.waitForFlow("java-webhook-submission-" + id, Duration.ofSeconds(15));
            assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
            assertEquals(
                    "{\"type\":\"submitted\"}",
                    result.getSingleOutput(WebhookRequestEvent.class).jsonBody);
        } finally {
            context.getCancellation().cancel();
            running.get(20, TimeUnit.SECONDS);
        }
    }
}
