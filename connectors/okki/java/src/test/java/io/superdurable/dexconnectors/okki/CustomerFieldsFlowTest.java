// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.okki;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

@Tag("dex-dev")
class CustomerFieldsFlowTest {

    @TempDir Path directory;

    @Test
    void renewAndRetryFieldDictionary() throws Exception {
        Fixture fixture = new Fixture();
        CustomerFields result =
                read(
                        new ListCustomerFieldsFlow(fixture.client.listCustomerFields()),
                        new ListCustomerFieldsInput(),
                        CustomerFields.class);
        assertEquals(1, result.fields.size());
        assertEquals("9223372036854775807123", result.fields.get(0).id);
        assertEquals("阶段", result.fields.get(0).name);
        assertEquals(7, result.fields.get(0).fieldType);
        fixture.verify();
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
                new Thread(serving, "okki-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "okki-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }

    static final class Fixture {
        final AtomicInteger exchanges = new AtomicInteger(), reads = new AtomicInteger();
        final OkkiClient client;
        final LoadedProject project;

        Fixture() throws Exception {
            project = OkkiTestProject.exampleProject("test-id", "test-secret");
            OkkiClient.fromProject(project, "okki");
            client =
                    new OkkiClient(
                            OkkiCredentials.fromProject(project, "okki"),
                            "https://api-sandbox.xiaoman.cn",
                            request -> {
                                int status = 200;
                                String body;
                                if (request.getUrl()
                                        .equals(
                                                "https://api-sandbox.xiaoman.cn/v1/oauth2/access_token")) {
                                    assertEquals("POST", request.getMethod());
                                    assertEquals(Duration.ofSeconds(15), request.getTimeout());
                                    assertNull(request.getHeaders().get("Authorization"));
                                    Map<String, String> form = new TreeMap<>();
                                    for (String pair :
                                            new String(request.getBody(), StandardCharsets.UTF_8)
                                                    .split("&")) {
                                        String[] parts = pair.split("=", 2);
                                        form.put(parts[0], parts[1]);
                                    }
                                    Map<String, String> expected = new TreeMap<>();
                                    expected.put("scope", "company");
                                    expected.put("grant_type", "client_credentials");
                                    expected.put("client_id", "test-id");
                                    expected.put("client_secret", "test-secret");
                                    assertEquals(expected, form);
                                    body =
                                            OkkiClient.JSON
                                                    .createObjectNode()
                                                    .put(
                                                            "access_token",
                                                            "test-bearer-"
                                                                    + exchanges.incrementAndGet())
                                                    .put("token_type", "Bearer")
                                                    .toString();
                                } else {
                                    int read = reads.incrementAndGet();
                                    assertEquals("GET", request.getMethod());
                                    assertEquals(
                                            read == 1 ? "test-bearer-1" : "test-bearer-2",
                                            request.getHeaders().get("Authorization"));
                                    assertEquals(
                                            "https://api-sandbox.xiaoman.cn/v1/company/fields?type=company",
                                            request.getUrl());
                                    if (read == 1) {
                                        ConnectionKey key = new ConnectionKey("okki", "okki");
                                        ConnectionStore.LoadedMaterial loaded =
                                                project.getConnections()
                                                        .readCredentialMaterial(key);
                                        project.getConnections()
                                                .replaceCredential(
                                                        key,
                                                        loaded.getConnection().getRevision(),
                                                        new CredentialMaterial(
                                                                loaded.getMaterial()
                                                                        .getCredentials(),
                                                                io.superdurable.dexconnectors.sdk
                                                                        .Rfc3339NanoTimestamp
                                                                        .fromWire(
                                                                                "2000-01-01T00:00:00Z"),
                                                                loaded.getMaterial()
                                                                        .getAuthMethod()));
                                    }
                                    status = read == 1 ? 401 : read == 2 ? 503 : 200;
                                    body =
                                            "{\"code\":200,\"data\":[{\"id\":9223372036854775807123,\"name\":\"阶段\",\"field_type\":7,\"default\":\"excluded\"}]}";
                                }
                                return ProviderHttpResponse.buffered(
                                        status,
                                        ProviderHttpHeaders.EMPTY,
                                        body.getBytes(StandardCharsets.UTF_8));
                            },
                            1 << 20);
        }

        void verify() throws Exception {
            assertEquals(2, exchanges.get());
            assertEquals(3, reads.get());
            CredentialMaterial stored =
                    project.getConnections()
                            .readCredentialMaterial(new ConnectionKey("okki", "okki"))
                            .getMaterial();
            assertNotNull(stored.getExpiresAt());
            assertEquals("test-bearer-2", stored.getCredentials().path("access_token").asText());
            assertEquals("test-secret", stored.getCredentials().path("client_secret").asText());
        }
    }
}
