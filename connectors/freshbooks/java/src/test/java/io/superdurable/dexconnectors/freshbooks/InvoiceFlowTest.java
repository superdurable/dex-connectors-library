// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshbooks;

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
class InvoiceFlowTest {

    @TempDir Path directory;

    @Test
    void refreshAndRetryInvoice() throws Exception {
        Fixture fixture = new Fixture(true);
        Invoice result =
                read(
                        new GetInvoiceFlow(fixture.client.getInvoice()),
                        new GetInvoiceInput("KAG77", Long.MAX_VALUE),
                        Invoice.class);
        verifyInvoice(result);
        fixture.verify();
    }

    @Test
    void refreshAndRetryInvoicePage() throws Exception {
        Fixture fixture = new Fixture(false);
        InvoicePage page =
                read(
                        new ListInvoicesFlow(fixture.client.listInvoices()),
                        new ListInvoicesInput("KAG77", 0),
                        InvoicePage.class);
        assertEquals("KAG77", page.accountId);
        assertEquals(1, page.page);
        assertEquals(3, page.pageCount);
        assertEquals(201, page.total);
        assertEquals(1, page.invoices.size());
        verifyInvoice(page.invoices.get(0));
        fixture.verify();
    }

    private static void verifyInvoice(Invoice invoice) {
        assertEquals("KAG77", invoice.accountId);
        assertEquals(Long.MAX_VALUE, invoice.invoiceId);
        assertEquals("0007", invoice.invoiceNumber);
        assertEquals("-000.314159265358979323846", invoice.amount);
        assertEquals("CAD", invoice.currencyCode);
        assertEquals("paid", invoice.paymentStatus);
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
                new Thread(serving, "freshbooks-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "freshbooks-" + UUID.randomUUID();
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
        final FreshBooksClient client;
        final LoadedProject project;

        Fixture(boolean lookup) throws Exception {
            project = FreshBooksTestProject.exampleProject("test-id", "test-secret");
            FreshBooksClient.fromProject(project, "freshbooks");
            client =
                    new FreshBooksClient(
                            FreshBooksCredentials.fromProject(project, "freshbooks"),
                            "https://api.freshbooks.com",
                            "https://dex.example/callback",
                            request -> {
                                int status = 200;
                                String body;
                                if (request.getUrl().endsWith("/token")) {
                                    assertEquals("POST", request.getMethod());
                                    assertEquals(
                                            "https://api.freshbooks.com/auth/oauth/token",
                                            request.getUrl());
                                    assertEquals(
                                            "application/json",
                                            request.getHeaders().get("Content-Type"));
                                    assertEquals(
                                            FreshBooksClient.JSON
                                                    .createObjectNode()
                                                    .put("client_id", "test-id")
                                                    .put("client_secret", "test-secret")
                                                    .put("grant_type", "refresh_token")
                                                    .put("refresh_token", "test-refresh")
                                                    .put(
                                                            "redirect_uri",
                                                            "https://dex.example/callback"),
                                            FreshBooksClient.JSON.readTree(request.getBody()));
                                    exchanges.incrementAndGet();
                                    body =
                                            "{\"access_token\":\"test-bearer\",\"refresh_token\":\"rotated\",\"expires_in\":3600,\"token_type\":\"Bearer\"}";
                                } else {
                                    assertEquals("GET", request.getMethod());
                                    assertEquals(
                                            "Bearer test-bearer",
                                            request.getHeaders().get("Authorization"));
                                    assertEquals(
                                            "https://api.freshbooks.com/accounting/account/KAG77/invoices/invoices"
                                                    + (lookup
                                                            ? "/9223372036854775807"
                                                            : "?page=1&per_page=100"),
                                            request.getUrl());
                                    if (reads.incrementAndGet() == 1) status = 503;
                                    String invoice =
                                            "{\"accountid\":\"KAG77\",\"invoiceid\":9223372036854775807,\"invoice_number\":\"0007\",\"amount\":{\"amount\":\"-000.314159265358979323846\",\"code\":\"CAD\"},\"payment_status\":\"paid\",\"contact_email\":\"excluded@example.org\"}";
                                    body =
                                            "{\"response\":{\"result\":"
                                                    + (lookup
                                                            ? "{\"invoice\":" + invoice + "}"
                                                            : "{\"invoices\":["
                                                                    + invoice
                                                                    + "],\"page\":1,\"pages\":3,\"total\":201}")
                                                    + "}}";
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
                            .readCredentialMaterial(new ConnectionKey("freshbooks", "freshbooks"))
                            .getMaterial();
            assertNotNull(stored.getExpiresAt());
            assertEquals("rotated", stored.getCredentials().path("refresh_token").asText());
            assertEquals("test-bearer", stored.getCredentials().path("access_token").asText());
            assertEquals(
                    "test-secret", stored.getCredentials().path("oauth_client_secret").asText());
        }
    }
}
