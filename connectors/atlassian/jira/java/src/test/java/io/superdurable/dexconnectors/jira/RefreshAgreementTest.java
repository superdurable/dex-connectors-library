// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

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
                                "/META-INF/dex-connectors/atlassian/jira/refresh-authorization.json")) {
            authorization = JSON.readTree(Objects.requireNonNull(resource));
        }
        ManifestCredentialRefreshDriver<JiraCredentials> driver =
                new ManifestCredentialRefreshDriver<>(
                        "Jira",
                        authorization,
                        JiraCredentials.FIELDS,
                        request -> {
                            assertEquals(scenario.path("endpoint").asText(), request.getUrl());
                            assertEquals(
                                    Duration.ofNanos(
                                            scenario.path("tokenExchangeTimeoutNanoseconds")
                                                    .longValue()),
                                    request.getTimeout());
                            assertEquals("POST", request.getMethod());
                            assertEquals("application/json", request.getHeaders().get("Content-Type"));
                            assertFalse(request.getHeaders().containsKey("Authorization"));
                            assertEquals(scenario.get("parameters"), JSON.readTree(request.getBody()));
                            return ProviderHttpResponse.buffered(
                                    200,
                                    ProviderHttpHeaders.EMPTY,
                                    JSON.writeValueAsBytes(scenario.get("response")));
                        },
                        Collections.emptyMap(),
                        () -> now);
        JsonNode fields = scenario.get("credentials");
        JiraCredentials credentials =
                new JiraCredentials(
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
                                    JiraCredentials.FIELDS.withCredentialFields(
                                            credentials, changes),
                                    expiresAt,
                                    now)));
        }
        CredentialRefreshDriver.State<JiraCredentials> state =
                new CredentialRefreshDriver.State<>(credentials, null, now);
        switch (scenario.path("expectedError").asText("")) {
            case "reauthorization":
                assertThrows(ReauthorizationRequiredException.class, () -> driver.refresh(state));
                break;
            case "retryable":
                assertThrows(RetryException.class, () -> driver.refresh(state));
                break;
            case "":
                CredentialRefreshDriver.Result<JiraCredentials> result = driver.refresh(state);
                for (String name : JiraCredentials.FIELDS.getCredentialFieldNames()) {
                    String expected =
                            scenario.path("updates").path(name).asText(fields.path(name).asText());
                    assertEquals(
                            expected,
                            JiraCredentials.FIELDS.readCredentialField(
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
