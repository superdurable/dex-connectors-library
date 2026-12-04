// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleforms;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.*;

import java.io.InputStream;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

class RefreshAgreementTest {
    private static final ObjectMapper JSON = new ObjectMapper();

    private static final java.security.KeyPair KEY_PAIR = generateKeyPair();

    private static java.security.KeyPair generateKeyPair() {
        try {
            java.security.KeyPairGenerator generator =
                    java.security.KeyPairGenerator.getInstance("RSA");
            generator.initialize(2048);
            return generator.generateKeyPair();
        } catch (java.security.GeneralSecurityException e) {
            throw new AssertionError(e);
        }
    }

    private static void verifyAssertion(String signed, JsonNode expected) throws Exception {
        String[] parts = signed.split("\\.");
        assertEquals(3, parts.length);
        Base64.Decoder decoder = Base64.getUrlDecoder();
        assertEquals("RS256", JSON.readTree(decoder.decode(parts[0])).path("alg").asText());
        JsonNode claims = JSON.readTree(decoder.decode(parts[1]));
        for (String[] names :
                new String[][] {
                    {"iss", "issuer"}, {"sub", "subject"}, {"aud", "audience"}, {"scope", "scope"}
                }) assertEquals(expected.get(names[1]), claims.get(names[0]));
        assertEquals(
                expected.required("lifetimeSeconds").asLong(),
                claims.required("exp").asLong() - claims.required("iat").asLong());
        java.security.Signature verifier = java.security.Signature.getInstance("SHA256withRSA");
        verifier.initVerify(KEY_PAIR.getPublic());
        verifier.update((parts[0] + "." + parts[1]).getBytes(StandardCharsets.US_ASCII));
        assertTrue(verifier.verify(decoder.decode(parts[2])));
    }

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
                                "/META-INF/dex-connectors/google/forms/refresh-authorization.json")) {
            authorization = JSON.readTree(Objects.requireNonNull(resource));
        }
        ManifestCredentialRefreshDriver<FormsCredentials> driver =
                new ManifestCredentialRefreshDriver<>(
                        "Google Forms",
                        authorization,
                        FormsCredentials.FIELDS,
                        request -> {
                            assertEquals(scenario.path("endpoint").asText(), request.getUrl());
                            if (scenario.has("tokenExchangeTimeoutNanoseconds"))
                                assertEquals(
                                        Duration.ofNanos(
                                                scenario.get("tokenExchangeTimeoutNanoseconds")
                                                        .asLong()),
                                        request.getTimeout());
                            assertEquals("POST", request.getMethod());
                            ObjectNode parameters = JSON.createObjectNode();
                            for (String pair :
                                    new String(request.getBody(), StandardCharsets.UTF_8)
                                            .split("&")) {
                                String[] fields = pair.split("=", 2);
                                parameters.put(
                                        URLDecoder.decode(fields[0], "UTF-8"),
                                        URLDecoder.decode(fields[1], "UTF-8"));
                            }
                            if (scenario.has("assertion")) {
                                try {
                                    verifyAssertion(
                                            parameters.remove("assertion").asText(),
                                            scenario.get("assertion"));
                                } catch (Exception invalid) {
                                    throw new AssertionError(invalid);
                                }
                            }
                            assertEquals(scenario.get("parameters"), parameters);
                            assertNull(request.getHeaders().get("Authorization"));
                            return ProviderHttpResponse.buffered(
                                    200,
                                    ProviderHttpHeaders.EMPTY,
                                    JSON.writeValueAsBytes(scenario.get("response")));
                        },
                        Collections.emptyMap(),
                        () -> now);
        JsonNode fields = scenario.get("credentials");
        FormsCredentials credentials =
                !scenario.has("assertion")
                        ? FormsCredentials.oauth(
                                fields.path("oauth_client_id").asText(),
                                new SecretString(fields.path("oauth_client_secret").asText()),
                                new SecretString(fields.path("access_token").asText()),
                                new SecretString(fields.path("refresh_token").asText()))
                        : FormsCredentials.delegated(
                                new SecretString(
                                        ((ObjectNode) scenario.get("keyMembers").deepCopy())
                                                .put(
                                                        "private_key",
                                                        "-----BEGIN PRIVATE KEY-----\n"
                                                                + Base64.getMimeEncoder(
                                                                                64, new byte[] {10})
                                                                        .encodeToString(
                                                                                KEY_PAIR.getPrivate()
                                                                                        .getEncoded())
                                                                + "\n-----END PRIVATE KEY-----\n")
                                                .toString()),
                                fields.required("delegated_user").asText(),
                                new SecretString(fields.required("access_token").asText()));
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
                                    FormsCredentials.FIELDS.withCredentialFields(
                                            credentials, changes),
                                    expiresAt,
                                    now)));
        }
        CredentialRefreshDriver.State<FormsCredentials> state =
                new CredentialRefreshDriver.State<>(credentials, null, now);
        switch (scenario.path("expectedError").asText("")) {
            case "reauthorization":
                assertThrows(ReauthorizationRequiredException.class, () -> driver.refresh(state));
                break;
            case "retryable":
                assertThrows(RetryException.class, () -> driver.refresh(state));
                break;
            case "":
                CredentialRefreshDriver.Result<FormsCredentials> result = driver.refresh(state);
                assertEquals(
                        scenario.required("methodId").asText(),
                        FormsCredentials.FIELDS.readAuthMethodId(result.getCredentials()));
                for (String name : FormsCredentials.FIELDS.getCredentialFieldNames()) {
                    String expected =
                            scenario.path("updates")
                                    .path(name)
                                    .asText(
                                            FormsCredentials.FIELDS.readCredentialField(
                                                    credentials, name));
                    assertEquals(
                            expected,
                            FormsCredentials.FIELDS.readCredentialField(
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
