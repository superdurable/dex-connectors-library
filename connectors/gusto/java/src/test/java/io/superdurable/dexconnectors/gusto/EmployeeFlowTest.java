// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gusto;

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
class EmployeeFlowTest {

    @TempDir Path directory;

    @Test
    void refreshAndRetryEmployee() throws Exception {
        Fixture fixture = new Fixture(true);
        Employee result =
                read(
                        new GetEmployeeFlow(fixture.client.getEmployee()),
                        new GetEmployeeInput("90a68db5-cb3a-4f64-bb60-c0a934ee7600"),
                        Employee.class);
        verifyEmployee(result);
        fixture.verify();
    }

    @Test
    void refreshAndRetryEmployeesPage() throws Exception {
        Fixture fixture = new Fixture(false);
        EmployeesPage page =
                read(
                        new ListEmployeesFlow(fixture.client.listEmployees()),
                        new ListEmployeesInput("7d61f73e-a18c-46a5-88e2-2bfa894657d7", 2, 100),
                        EmployeesPage.class);
        assertEquals(1, page.employees.size());
        verifyEmployee(page.employees.get(0));
        fixture.verify();
    }

    private static void verifyEmployee(Employee employee) {
        assertEquals("90A68DB5-CB3A-4F64-BB60-C0A934EE7600", employee.employeeId);
        assertEquals("7D61F73E-A18C-46A5-88E2-2BFA894657D7", employee.companyId);
        assertEquals(" Ada ", employee.firstName);
        assertEquals("Lovelace", employee.lastName);
        assertEquals("", employee.email);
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
                new Thread(serving, "gusto-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "gusto-" + UUID.randomUUID();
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
        final GustoClient client;
        final LoadedProject project;

        Fixture(boolean lookup) throws Exception {
            project = GustoTestProject.exampleProject("test-id", "test-secret");
            GustoClient.fromProject(project, "gusto");
            client =
                    new GustoClient(
                            GustoCredentials.fromProject(project, "gusto"),
                            "https://api.gusto.com",
                            "https://dex.example/callback",
                            request -> {
                                int status = 200;
                                String body;
                                if (request.getUrl().endsWith("/token")) {
                                    assertEquals("POST", request.getMethod());
                                    assertEquals(
                                            "https://api.gusto.com/oauth/token", request.getUrl());
                                    assertEquals(
                                            "application/json",
                                            request.getHeaders().get("Content-Type"));
                                    assertEquals(
                                            GustoClient.JSON
                                                    .createObjectNode()
                                                    .put("client_id", "test-id")
                                                    .put("client_secret", "test-secret")
                                                    .put("grant_type", "refresh_token")
                                                    .put("refresh_token", "test-refresh")
                                                    .put(
                                                            "redirect_uri",
                                                            "https://dex.example/callback"),
                                            GustoClient.JSON.readTree(request.getBody()));
                                    exchanges.incrementAndGet();
                                    body =
                                            "{\"access_token\":\"test-bearer\",\"refresh_token\":\"rotated\",\"expires_in\":3600,\"token_type\":\"Bearer\"}";
                                } else {
                                    assertEquals("GET", request.getMethod());
                                    assertEquals(
                                            "Bearer test-bearer",
                                            request.getHeaders().get("Authorization"));
                                    assertEquals(
                                            "2026-06-15",
                                            request.getHeaders().get("X-Gusto-Api-Version"));
                                    assertEquals(
                                            "https://api.gusto.com"
                                                    + (lookup
                                                            ? "/v1/employees/90a68db5-cb3a-4f64-bb60-c0a934ee7600"
                                                            : "/v1/companies/7d61f73e-a18c-46a5-88e2-2bfa894657d7/employees?page=2&per=100"),
                                            request.getUrl());
                                    if (reads.incrementAndGet() == 1) status = 503;
                                    String employee =
                                            "{\"uuid\":\"90A68DB5-CB3A-4F64-BB60-C0A934EE7600\",\"company_uuid\":\"7D61F73E-A18C-46A5-88E2-2BFA894657D7\",\"first_name\":\""
                                                + " Ada \",\"last_name\":\"Lovelace\",\"email\":null,\"compensation\":{\"salary\":\"excluded\"}}";
                                    body = lookup ? employee : "[" + employee + "]";
                                }
                                return ProviderHttpResponse.buffered(
                                        status,
                                        ProviderHttpHeaders.EMPTY,
                                        body.getBytes(StandardCharsets.UTF_8));
                            },
                            1 << 20);
        }

        void verify() throws Exception {
            assertEquals(1, exchanges.get());
            assertEquals(2, reads.get());
            CredentialMaterial stored =
                    project.getConnections()
                            .readCredentialMaterial(new ConnectionKey("gusto", "gusto"))
                            .getMaterial();
            assertNotNull(stored.getExpiresAt());
            assertEquals("rotated", stored.getCredentials().path("refresh_token").asText());
            assertEquals("test-bearer", stored.getCredentials().path("access_token").asText());
            assertEquals(
                    "test-secret", stored.getCredentials().path("oauth_client_secret").asText());
        }
    }
}
