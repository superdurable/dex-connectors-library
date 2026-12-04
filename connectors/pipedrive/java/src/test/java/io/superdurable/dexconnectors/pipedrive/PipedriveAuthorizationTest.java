// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;
import java.util.concurrent.atomic.AtomicInteger;

class PipedriveAuthorizationTest {
    private static final String TOKEN = "test-oauth-access-token";
    private static final GetObjectInput INPUT = new GetObjectInput("deals", "301");

    @Test
    void oauthUsesTheCompanyApiOriginAndRejectsReflectedSecrets() throws Exception {
        AtomicInteger requests = new AtomicInteger();
        ProviderHttpTransport transport =
                request -> {
                    assertEquals(
                            "https://company.pipedrive.com/api/v2/deals/301", request.getUrl());
                    assertEquals("Bearer " + TOKEN, request.getHeaders().get("Authorization"));
                    assertFalse(request.getHeaders().containsKey("X-Api-Token"));
                    // An escaped token must be detected after JSON decoding.
                    String body =
                            "{\"success\":true,\"data\":{\"id\":301,\"title\":\"test-oauth-access\\u002dtoken\"}}";
                    requests.incrementAndGet();
                    return ProviderHttpResponse.buffered(
                            200, ProviderHttpHeaders.EMPTY, body.getBytes(StandardCharsets.UTF_8));
                };
        QueryAttempt<CRMObject> result =
                client("https://company.pipedrive.com", transport)
                        .getObject()
                        .invoke(call(), INPUT);
        assertEquals("invalidResponse", result.getBranch());
        assertEquals(FailureKind.PROTOCOL, result.getFailure().getKind());
        assertTrue(result.getValue().fields.isEmpty());
        assertEquals(1, requests.get());
    }

    @Test
    void rejectsAnOAuthApiOriginOutsidePipedriveBeforeSending() throws Exception {
        ProviderHttpTransport unexpected =
                request -> {
                    throw new AssertionError("Provider must not be called");
                };
        QueryAttempt<CRMObject> result =
                client("https://other.example.test", unexpected).getObject().invoke(call(), INPUT);
        assertEquals("defect", result.getBranch());
        assertEquals(FailureKind.AUTHENTICATION, result.getFailure().getKind());
    }

    private static PipedriveClient client(String apiDomain, ProviderHttpTransport transport) {
        PipedriveCredentials keys =
                PipedriveCredentials.oauth(
                        "fixture-client",
                        new SecretString("test-oauth-secret"),
                        new SecretString(TOKEN),
                        new SecretString("test-oauth-refresh"),
                        apiDomain);
        return new PipedriveClient(
                "https://api.pipedrive.com", 0, call -> keys, transport, transport);
    }

    private static Call call() {
        return Call.create(
                CallId.of("00000000-0000-4000-8000-000000000012"),
                new ConnectionRef("pipedrive", "pipedrive"),
                new OperationRef("pipedrive", "getObject"),
                null,
                1);
    }
}
