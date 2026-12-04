// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.greenhouse;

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
class CandidateProfileFlowTest {

    @TempDir Path directory;

    @Test
    void refreshAndRetryCandidateProfile() throws Exception {
        Fixture fixture = new Fixture(true);
        CandidateProfile result =
                read(
                        new GetCandidateFlow(fixture.client.getCandidate()),
                        new GetCandidateInput(Long.MAX_VALUE),
                        CandidateProfile.class);
        verifyCandidateProfile(result);
        fixture.verify();
    }

    @Test
    void refreshAndRetryCandidateProfilesPage() throws Exception {
        Fixture fixture = new Fixture(false);
        CandidateProfilesPage page =
                read(
                        new ListCandidatesFlow(fixture.client.listCandidates()),
                        new ListCandidatesInput(0, "a+/="),
                        CandidateProfilesPage.class);
        assertEquals("next+/=", page.nextCursor);
        assertEquals(1, page.candidates.size());
        verifyCandidateProfile(page.candidates.get(0));
        fixture.verify();
    }

    private static void verifyCandidateProfile(CandidateProfile candidate) {
        assertEquals(Long.MAX_VALUE, candidate.id);
        assertEquals("", candidate.firstName);
        assertEquals("Candidate", candidate.lastName);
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
                        new FutureTask<>(() -> {
                            worker.start();
                            return null;
                        });
                new Thread(serving, "greenhouse-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "greenhouse-" + UUID.randomUUID();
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
        final GreenhouseClient client;
        final LoadedProject project;

        Fixture(boolean lookup) throws Exception {
            project = GreenhouseTestProject.exampleProject("test-id", "test-secret");
            GreenhouseClient.fromProject(project, "greenhouse");
            client =
                    new GreenhouseClient(
                            GreenhouseCredentials.fromProject(project, "greenhouse"),
                            "https://harvest.greenhouse.io/v3",
                            request -> {
                                int status = 200;
                                String body;
                                if (request.getUrl().equals("https://auth.greenhouse.io/token")) {
                                    assertEquals("POST", request.getMethod());
                                    assertEquals(Duration.ofSeconds(8), request.getTimeout());
                                    assertEquals(
                                            "Basic dGVzdC1pZDp0ZXN0LXNlY3JldA==",
                                            request.getHeaders().get("Authorization"));
                                    assertEquals(
                                            "grant_type=client_credentials",
                                            new String(request.getBody(), StandardCharsets.UTF_8));
                                    body =
                                            GreenhouseClient.JSON
                                                    .createObjectNode()
                                                    .put(
                                                            "access_token",
                                                            "test-bearer-"
                                                                    + exchanges.incrementAndGet())
                                                    .put("expires_in", 3600)
                                                    .put("token_type", "Bearer")
                                                    .toString();
                                } else {
                                    int read = reads.incrementAndGet();
                                    assertEquals("GET", request.getMethod());
                                    assertEquals(
                                            read == 1
                                                    ? "Bearer test-bearer-1"
                                                    : "Bearer test-bearer-2",
                                            request.getHeaders().get("Authorization"));
                                    assertEquals(
                                            "https://harvest.greenhouse.io/v3"
                                                    + (lookup
                                                            ? "/candidates?fields=id%2Cfirst_name%2Clast_name&ids=9223372036854775807&per_page=1"
                                                            : "/candidates?cursor=a%2B%2F%3D"),
                                            request.getUrl());
                                    if (read == 1) {
                                        ConnectionKey key =
                                                new ConnectionKey("greenhouse", "greenhouse");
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
                                            "[{\"id\":9223372036854775807,\"first_name\":null,\"last_name\":\"Candidate\",\"email\":\"excluded@example.org\"}]";
                                }
                                return ProviderHttpResponse.buffered(
                                        status,
                                        new ProviderHttpHeaders(
                                                Collections.singletonMap(
                                                        "Link",
                                                        Collections.singletonList(
                                                                "<https://harvest.greenhouse.io/v3/candidates?cursor=next%2B%2F%3D>;"
                                                                    + " rel=\"next\""))),
                                        body.getBytes(StandardCharsets.UTF_8));
                            },
                            1 << 20);
        }

        void verify() throws Exception {
            assertEquals(2, exchanges.get());
            assertEquals(3, reads.get());
            CredentialMaterial stored =
                    project.getConnections()
                            .readCredentialMaterial(new ConnectionKey("greenhouse", "greenhouse"))
                            .getMaterial();
            assertNotNull(stored.getExpiresAt());
            assertEquals("test-bearer-2", stored.getCredentials().path("access_token").asText());
            assertEquals("test-secret", stored.getCredentials().path("client_secret").asText());
        }
    }
}
