// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;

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
                                "/META-INF/dex-connectors/superdurable/oauth2-http/refresh-authorization.json")) {
            authorization = JSON.readTree(Objects.requireNonNull(resource));
        }
        Map<String, Object> settings = new HashMap<>();
        scenario.required("settings")
                .fields()
                .forEachRemaining(field -> settings.put(field.getKey(), field.getValue().asText()));
        ManifestCredentialRefreshDriver<OAuth2HttpCredentials> driver =
                new ManifestCredentialRefreshDriver<>(
                        "OAuth 2.0 API",
                        authorization,
                        OAuth2HttpCredentials.FIELDS,
                        request -> {
                            assertEquals(scenario.path("endpoint").asText(), request.getUrl());
                            assertEquals(
                                    Duration.ofNanos(
                                            scenario.path("tokenExchangeTimeoutNanoseconds")
                                                    .longValue()),
                                    request.getTimeout());
                            assertEquals("POST", request.getMethod());
                            assertEquals(
                                    "client_secret_post", scenario.required("clientAuth").asText());
                            assertFalse(request.getHeaders().containsKey("Authorization"));
                            com.fasterxml.jackson.databind.node.ObjectNode parameters =
                                    JSON.createObjectNode();
                            for (String pair :
                                    new String(
                                                    request.getBody(),
                                                    java.nio.charset.StandardCharsets.UTF_8)
                                            .split("&")) {
                                String[] parts = pair.split("=", 2);
                                parameters.put(
                                        java.net.URLDecoder.decode(parts[0], "UTF-8"),
                                        java.net.URLDecoder.decode(parts[1], "UTF-8"));
                            }
                            assertEquals(scenario.get("parameters"), parameters);
                            return ProviderHttpResponse.buffered(
                                    200,
                                    ProviderHttpHeaders.EMPTY,
                                    JSON.writeValueAsBytes(scenario.get("response")));
                        },
                        settings,
                        () -> now);
        JsonNode fields = scenario.get("credentials");
        OAuth2HttpCredentials credentials =
                new OAuth2HttpCredentials(
                        fields.path("oauth_client_id").asText(),
                        new SecretString(fields.path("oauth_client_secret").asText()),
                        new SecretString(fields.path("access_token").asText()),
                        new SecretString(fields.path("refresh_token").asText()));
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
                                    OAuth2HttpCredentials.FIELDS.withCredentialFields(
                                            credentials, changes),
                                    expiresAt,
                                    now)));
        }
        CredentialRefreshDriver.State<OAuth2HttpCredentials> state =
                new CredentialRefreshDriver.State<>(credentials, null, now);
        switch (scenario.path("expectedError").asText("")) {
            case "reauthorization":
                assertThrows(ReauthorizationRequiredException.class, () -> driver.refresh(state));
                break;
            case "retryable":
                assertThrows(RetryException.class, () -> driver.refresh(state));
                break;
            case "":
                CredentialRefreshDriver.Result<OAuth2HttpCredentials> result =
                        driver.refresh(state);
                for (String name : OAuth2HttpCredentials.FIELDS.getCredentialFieldNames()) {
                    String expected =
                            scenario.path("updates").path(name).asText(fields.path(name).asText());
                    assertEquals(
                            expected,
                            OAuth2HttpCredentials.FIELDS.readCredentialField(
                                    result.getCredentials(), name));
                }
                assertEquals(
                        now.plusSeconds(scenario.path("response").path("expires_in").longValue()),
                        result.getExpiresAt());
                break;
            default:
                throw new AssertionError("unknown refresh result");
        }
    }
}
