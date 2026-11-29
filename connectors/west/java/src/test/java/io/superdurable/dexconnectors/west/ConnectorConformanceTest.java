// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.west;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/west/scenarios.json",
                "https://api.west.cn",
                "west",
                "listDomains",
                "private-test-key",
                "",
                "listDomains-oversized");
    }

    @org.junit.jupiter.api.Test
    void rejectsUntrustedOrigin() {
        org.junit.jupiter.api.Assertions.assertThrows(
                IllegalArgumentException.class,
                () ->
                        new DomainCatalog.ListDomainsOperation(
                                call -> null,
                                "https://example.org/prefix",
                                request -> {
                                    throw new AssertionError();
                                },
                                2097152));
    }

    @org.junit.jupiter.api.Test
    void decodesEveryGbkBytePairLikeTheGoConnector() throws Exception {
        java.io.ByteArrayOutputStream corpus = new java.io.ByteArrayOutputStream();
        corpus.write(new byte[] {(byte) 0x81, 0x30, (byte) 0x81, 0x30, 10});
        for (int first = 0; first <= 255; first++)
            for (int second = 0; second <= 255; second++) {
                corpus.write(first);
                corpus.write(second);
                corpus.write(10);
            }
        byte[] text =
                DomainCatalog.decodeProviderText(corpus.toByteArray())
                        .getBytes(java.nio.charset.StandardCharsets.UTF_8);
        byte[] digest = java.security.MessageDigest.getInstance("MD5").digest(text);
        org.junit.jupiter.api.Assertions.assertEquals(
                "77a9979336be5167c818294226ecfa5e",
                String.format("%032x", new java.math.BigInteger(1, digest)));
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        DomainCatalog.ListDomainsOperation operation =
                new DomainCatalog.ListDomainsOperation(
                        callIdentity ->
                                new DomainCatalog.Credentials(
                                        "zhangsan", new SecretString("REDACTED_API_PASSWORD")),
                        "https://api.west.cn",
                        transport,
                        scenario.path("name").asText().endsWith("-oversized") ? 8 : limit,
                        java.time.Clock.fixed(
                                java.time.Instant.parse(scenario.get("fixedClock").asText()),
                                java.time.ZoneOffset.UTC));
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(scenario.get("input"), DomainCatalog.ListDomainsInput.class));
    }
}
