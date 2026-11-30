// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.examples;

import static org.junit.jupiter.api.Assertions.*;

import com.sun.net.httpserver.HttpServer;

import io.superdurable.dexconnectors.basecamp.AccountDirectory;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.Test;

import software.amazon.awssdk.auth.credentials.*;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;

import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.atomic.AtomicInteger;

class HostedProjectStorageTest {
    @Test
    void loadsVersionedSnapshotOverHttp() throws Exception {
        Scope scope = new Scope("sample-project", "preview");
        InMemoryObjectStore objects = new InMemoryObjectStore();
        ConfigurationStore configurations = new ConfigurationStore(objects, scope);
        configurations.writeConfiguration(
                0,
                Configuration.newBuilder(scope, 1)
                        .addConnection(
                                new ConnectionConfiguration(
                                        "basecamp", "basecamp", "example", "basecamp", null))
                        .build());
        SnapshotRef snapshot = configurations.freezeConfiguration(1);
        ProjectObject object = objects.readObject(snapshot.getKey(), snapshot.getVersion());
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        AtomicInteger reads = new AtomicInteger();
        java.util.List<com.sun.net.httpserver.Headers> writes =
                new java.util.concurrent.CopyOnWriteArrayList<>();
        String kmsKey = "arn:aws:kms:us-east-1:000000000000:key/fixture";
        server.createContext(
                "/",
                exchange -> {
                    try {
                        String query = exchange.getRequestURI().getRawQuery();
                        byte[] body;
                        if ("PUT".equals(exchange.getRequestMethod())) {
                            writes.add(exchange.getRequestHeaders());
                            while (exchange.getRequestBody().read() != -1) {}
                            if (writes.size() > 2) {
                                exchange.sendResponseHeaders(503, -1);
                            } else {
                                exchange.getResponseHeaders()
                                        .set("x-amz-version-id", "write-" + writes.size());
                                exchange.getResponseHeaders().set("ETag", "etag-" + writes.size());
                                exchange.sendResponseHeaders(200, -1);
                            }
                            return;
                        }
                        if ("versioning".equals(query) || "versioning=".equals(query)) {
                            body =
                                    "<VersioningConfiguration><Status>Enabled</Status></VersioningConfiguration>"
                                            .getBytes(StandardCharsets.UTF_8);
                        } else if (("/fixture-bucket/" + snapshot.getKey())
                                        .equals(exchange.getRequestURI().getPath())
                                && ("versionId=" + snapshot.getVersion()).equals(query)) {
                            reads.incrementAndGet();
                            exchange.getResponseHeaders()
                                    .set("x-amz-version-id", snapshot.getVersion());
                            exchange.getResponseHeaders().set("ETag", object.getEtag());
                            body = object.getContents();
                        } else {
                            exchange.sendResponseHeaders(404, -1);
                            return;
                        }
                        exchange.sendResponseHeaders(200, body.length);
                        exchange.getResponseBody().write(body);
                    } finally {
                        exchange.close();
                    }
                });
        server.start();
        try {
            Map<String, String> env = new HashMap<>();
            env.put("DEX_PROJECT_STORAGE_BUCKET", "fixture-bucket");
            env.put(
                    "DEX_PROJECT_STORAGE_ENDPOINT",
                    "http://127.0.0.1:" + server.getAddress().getPort());
            env.put("DEX_PROJECT_ALLOW_LOCAL_STORAGE", "true");
            env.put("DEX_PROJECT_ID", "sample-project");
            env.put("DEX_PROJECT_SCOPE", "preview");
            env.put("DEX_PROJECT_CONFIG_KEY", snapshot.getKey());
            env.put("DEX_PROJECT_CONFIG_VERSION", snapshot.getVersion());
            env.put("DEX_PROJECT_CONFIG_DIGEST", snapshot.getDigest());
            try (HostedProjectStorage storage =
                    HostedProjectStorage.open(
                            env,
                            S3Client.builder()
                                    .region(Region.US_EAST_1)
                                    .credentialsProvider(
                                            StaticCredentialsProvider.create(
                                                    AwsBasicCredentials.create(
                                                            "fixture-client",
                                                            "fixture-secret"))))) {
                LoadedProject project = storage.load();
                assertNotNull(AccountDirectory.fromProject(project, "basecamp"));
                assertEquals(1, reads.get());
                S3ObjectStore store =
                        S3ObjectStore.create(storage, "fixture-bucket", "", kmsKey, false);
                byte[] content = "{}".getBytes(StandardCharsets.UTF_8);
                ProjectObject created = store.createObject("credential", content);
                store.compareAndSwapObject("credential", created.getEtag(), content);
                assertEquals("*", writes.get(0).getFirst("If-None-Match"));
                assertEquals(created.getEtag(), writes.get(1).getFirst("If-Match"));
                assertEquals("aws:kms", writes.get(1).getFirst("x-amz-server-side-encryption"));
                assertEquals(
                        kmsKey,
                        writes.get(1).getFirst("x-amz-server-side-encryption-aws-kms-key-id"));
                assertThrows(
                        OutcomeUnknownException.class,
                        () -> store.createObject("another", content));
                assertEquals(3, writes.size());
            }
        } finally {
            server.stop(0);
        }
    }
}
