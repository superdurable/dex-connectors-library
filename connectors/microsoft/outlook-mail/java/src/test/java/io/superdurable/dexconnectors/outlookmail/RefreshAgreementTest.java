// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.*;

import java.io.InputStream;
import java.time.*;
import java.util.*;

class RefreshAgreementTest {
    private static final ObjectMapper JSON = new ObjectMapper();

    @TestFactory
    Iterable<DynamicTest> replayManifestGrants() throws Exception {
        List<DynamicTest> tests = new ArrayList<>();
        try (InputStream cases = getClass().getResourceAsStream("/refresh-agreement-cases.json")) {
            for (JsonNode scenario : JSON.readTree(Objects.requireNonNull(cases)))
                tests.add(
                        DynamicTest.dynamicTest(
                                scenario.path("name").asText(), () -> checkGrant(scenario)));
        }
        assertFalse(tests.isEmpty());
        return tests;
    }

    private void checkGrant(JsonNode scenario) throws Exception {
        Instant now = Instant.now();
        JsonNode authorization;
        try (InputStream resource =
                getClass()
                        .getResourceAsStream(
                                "/META-INF/dex-connectors/microsoft/outlook-mail/refresh-authorization.json")) {
            authorization = JSON.readTree(Objects.requireNonNull(resource));
        }
        ManifestCredentialRefreshDriver<OutlookCredentials> driver =
                new ManifestCredentialRefreshDriver<>(
                        "Microsoft",
                        authorization,
                        OutlookCredentials.ACCESSOR,
                        request -> {
                            assertEquals(scenario.path("endpoint").asText(), request.getUrl());
                            assertEquals(
                                    Duration.ofNanos(
                                            scenario.path("tokenExchangeTimeoutNanoseconds")
                                                    .longValue()),
                                    request.getTimeout());
                            assertEquals("POST", request.getMethod());
                            assertEquals("application/x-www-form-urlencoded", request.getHeaders().get("Content-Type"));
                            assertFalse(request.getHeaders().containsKey("Authorization"));
                            ObjectNode parameters = JSON.createObjectNode();
                            for (String pair : new String(request.getBody(), java.nio.charset.StandardCharsets.UTF_8).split("&")) {
                                String[] parts = pair.split("=", 2);
                                parameters.put(java.net.URLDecoder.decode(parts[0], "UTF-8"),
                                        java.net.URLDecoder.decode(parts[1], "UTF-8"));
                            }
                            assertEquals(scenario.required("parameters"), parameters);
                            return ProviderHttpResponse.buffered(
                                    200,
                                    ProviderHttpHeaders.EMPTY,
                                    JSON.writeValueAsBytes(scenario.get("response")));
                        },
                        Collections.emptyMap(),
                        () -> now);
        JsonNode fields = scenario.get("credentials");
        OutlookCredentials credentials = OutlookCredentials.fromMaterial(
                (ObjectNode) fields, scenario.required("methodId").textValue());
        for (JsonNode decision : scenario.get("refreshRequiredCases")) {
            Map<String, String> changes = new HashMap<>();
            decision.path("credentials")
                    .fields()
                    .forEachRemaining(
                            change -> changes.put(change.getKey(), change.getValue().asText()));
            String expiry = decision.path("expiresAt").asText();
            Instant expiresAt =
                    expiry.equals("fresh")
                            ? now.plusSeconds(3600)
                            : expiry.equals("expired") ? now.minusSeconds(1) : null;
            assertEquals(
                    decision.path("expected").asBoolean(),
                    driver.isRefreshRequired(
                            new CredentialRefreshDriver.State<>(
                                    OutlookCredentials.ACCESSOR.withCredentialFields(
                                            credentials, changes),
                                    expiresAt,
                                    now)));
        }
        CredentialRefreshDriver.State<OutlookCredentials> state =
                new CredentialRefreshDriver.State<>(credentials, null, now);
        switch (scenario.path("expectedError").asText("")) {
            case "reauthorization":
                assertThrows(ReauthorizationRequiredException.class, () -> driver.refresh(state));
                break;
            case "retryable":
                assertThrows(RetryException.class, () -> driver.refresh(state));
                break;
            case "":
                CredentialRefreshDriver.Result<OutlookCredentials> result = driver.refresh(state);
                for (String name : OutlookCredentials.ACCESSOR.getCredentialFieldNames()) {
                    String expected =
                            scenario.path("updates").path(name).asText(fields.path(name).asText());
                    assertEquals(
                            expected,
                            OutlookCredentials.ACCESSOR.readCredentialField(
                                    result.getCredentials(), name));
                }
                assertEquals(
                        now.plusMillis(scenario.path("expectedExpiryMilliseconds").asLong(
                                scenario.path("response").path("expires_in").longValue() * 1_000)),
                        result.getExpiresAt());
                break;
            default:
                throw new AssertionError("unknown refresh result");
        }
    }
}
