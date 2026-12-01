// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.OperationRef;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionStore;
import io.superdurable.dexconnectors.sdk.projectconfig.CredentialMaterial;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;

class ZohoOAuthTest {
    @Test
    void refreshesAndResendsOnceAfter401InSameDataCenter() throws Exception {
        LoadedProject project = ZohoProjectFixture.project("zoho-eu-oauth", "https://developer.zohoapis.eu");
        AtomicInteger requests = new AtomicInteger();
        AtomicInteger refreshes = new AtomicInteger();
        ZohoCrmClient client = ZohoCrmClient.fromProject(project, ZohoExampleOperations.CONNECTION_NAME, "",
                request -> {
                    if (requests.incrementAndGet() == 1) {
                        assertEquals("https://developer.zohoapis.eu/crm/v8/Deals/123", request.getUrl());
                        assertEquals("Zoho-oauthtoken synthetic-access", request.getHeaders().get("Authorization"));
                        ConnectionStore connections = project.getConnections();
                        ConnectionStore.LoadedMaterial previous = connections.readCredentialMaterial(ZohoProjectFixture.KEY);
                        connections.replaceCredential(ZohoProjectFixture.KEY, previous.getConnection().getRevision(),
                                new CredentialMaterial(previous.getMaterial().getCredentials(),
                                        Rfc3339NanoTimestamp.fromInstant(Instant.now().minusSeconds(5)), "zoho-eu-oauth"));
                        return response(401, "{\"code\":\"INVALID_TOKEN\"}");
                    }
                    assertEquals("https://sandbox.zohoapis.eu/crm/v8/Deals/123", request.getUrl());
                    assertEquals("Zoho-oauthtoken replacement-access", request.getHeaders().get("Authorization"));
                    return response(200, "{\"data\":[{\"id\":\"123\"}]}");
                },
                request -> {
                    refreshes.incrementAndGet();
                    assertEquals("https://accounts.zoho.eu/oauth/v2/token", request.getUrl());
                    assertTrue(new String(request.getBody(), StandardCharsets.UTF_8).contains("grant_type=refresh_token"));
                    return response(200, "{\"access_token\":\"replacement-access\","
                            + "\"api_domain\":\"https://sandbox.zohoapis.eu\",\"expires_in\":3600,\"token_type\":\"Bearer\"}");
                });
        QueryAttempt<ZohoRecord> result = client.getRecord().invoke(call(), new GetRecordInput("Deals", "123", null));
        assertEquals("found", result.getBranch());
        assertEquals(2, requests.get());
        assertEquals(1, refreshes.get());
        assertEquals("https://sandbox.zohoapis.eu", project.getConnections().readCredentialMaterial(ZohoProjectFixture.KEY)
                .getMaterial().getCredentials().required("api_domain").textValue());
    }

    @Test
    void rejectsStoredApiDomainInDifferentDataCenterBeforeSendingCredentials() throws Exception {
        LoadedProject project = ZohoProjectFixture.project("zoho-eu-oauth", "https://www.zohoapis.com");
        ZohoCrmClient client = ZohoCrmClient.fromProject(project, ZohoExampleOperations.CONNECTION_NAME, "",
                request -> { throw new AssertionError("Unexpected Zoho API request"); },
                request -> { throw new AssertionError("Unexpected OAuth request"); });
        QueryAttempt<ZohoRecord> result = client.getRecord().invoke(call(), new GetRecordInput("Deals", "123", null));
        assertEquals("defect", result.getBranch());
        assertEquals(FailureKind.AUTHENTICATION, result.getFailure().getKind());
    }

    @Test
    void scopeMismatchDoesNotRefresh() throws Exception {
        LoadedProject project = ZohoProjectFixture.project("zoho-us-oauth", "https://www.zohoapis.com");
        ZohoCrmClient client = ZohoCrmClient.fromProject(project, ZohoExampleOperations.CONNECTION_NAME, "",
                request -> response(401, "{\"code\":\"OAUTH_SCOPE_MISMATCH\"}"),
                request -> { throw new AssertionError("Unexpected OAuth request"); });
        QueryAttempt<ZohoRecord> result = client.getRecord().invoke(call(), new GetRecordInput("Deals", "123", null));
        assertEquals("providerRejected", result.getBranch());
        assertEquals(FailureKind.AUTHORIZATION, result.getFailure().getKind());
    }

    @Test
    void keepsProviderRejectionForAnUnexpiredToken() throws Exception {
        LoadedProject project = ZohoProjectFixture.project("zoho-us-oauth", "https://www.zohoapis.com");
        ZohoCrmClient client = ZohoCrmClient.fromProject(project, ZohoExampleOperations.CONNECTION_NAME, "",
                request -> response(401, "{\"code\":\"INVALID_TOKEN\"}"),
                request -> { throw new AssertionError("Unexpected OAuth request"); });
        QueryAttempt<ZohoRecord> result = client.getRecord().invoke(call(), new GetRecordInput("Deals", "123", null));
        assertEquals("providerRejected", result.getBranch());
        assertEquals(FailureKind.AUTHENTICATION, result.getFailure().getKind());
    }

    private static ProviderHttpResponse response(int status, String body) {
        return ProviderHttpResponse.buffered(status, ProviderHttpHeaders.EMPTY, body.getBytes(StandardCharsets.UTF_8));
    }

    private static Call call() {
        return Call.create(CallId.of("b41d1102-baa4-41dc-8e50-a574b38d863f"), new ConnectionRef("zoho", ZohoExampleOperations.CONNECTION_NAME),
                new OperationRef("zoho-crm", "getRecord"), null, 1);
    }
}
