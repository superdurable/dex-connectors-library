// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

@Tag("dex-dev")
class WebhookFlowTest {

    @TempDir Path directory;

    @Test
    void retriesWithStableIdAndVerifiableSignatures() throws Exception {
        java.util.List<String> ids = new ArrayList<>(), timestamps = new ArrayList<>();
        java.time.Clock clock =
                new java.time.Clock() {
                    long next = 1790769600;

                    public java.time.ZoneId getZone() {
                        return java.time.ZoneOffset.UTC;
                    }

                    public java.time.Clock withZone(java.time.ZoneId zone) {
                        return this;
                    }

                    public java.time.Instant instant() {
                        return java.time.Instant.ofEpochSecond(next++);
                    }
                };
        ProviderHttpTransport receiver =
                request -> {
                    assertEquals("https://receiver.example/events", request.getUrl());
                    String id = request.getHeaders().get("Webhook-Id"),
                            stamp = request.getHeaders().get("Webhook-Timestamp");
                    try {
                        javax.crypto.Mac mac = javax.crypto.Mac.getInstance("HmacSHA256");
                        mac.init(
                                new javax.crypto.spec.SecretKeySpec(
                                        "test-key".getBytes("UTF-8"), "HmacSHA256"));
                        mac.update((id + "." + stamp + ".").getBytes("UTF-8"));
                        assertEquals(
                                "v1,"
                                        + Base64.getEncoder()
                                                .encodeToString(mac.doFinal(request.getBody())),
                                request.getHeaders().get("Webhook-Signature"));
                    } catch (java.security.GeneralSecurityException e) {
                        throw new AssertionError(e);
                    }
                    ids.add(id);
                    timestamps.add(stamp);
                    return ProviderHttpResponse.buffered(
                            ids.size() == 1 ? 503 : 202, null, new byte[0]);
                };
        WebhookClient client =
                new WebhookClient(
                        call -> new io.superdurable.dexconnectors.sdk.SecretString("test-key"),
                        "https://receiver.example/events",
                        1024,
                        receiver,
                        clock);
        SendEventOutput result =
                read(
                        new SendEventFlow(client.sendEvent()),
                        new SendEventInput(WebhookClient.JSON.readTree("{\"kind\":\"example\"}")),
                        SendEventOutput.class);
        assertEquals(202, result.statusCode.intValue());
        assertEquals(Arrays.asList(result.webhookId, result.webhookId), ids);
        assertNotEquals(timestamps.get(0), timestamps.get(1));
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
                new Thread(serving, "webhook-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "webhook-" + UUID.randomUUID();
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
