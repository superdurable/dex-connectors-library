// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.snowflake;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.SecretString;

import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.Instant;
import java.util.Base64;

class SnowflakeCredentialsTest {
    @Test
    void rsaJwtMatchesSnowflakeClaimsAndVerifiesWithThePublicKey() throws Exception {
        KeyPairGenerator generator = KeyPairGenerator.getInstance("RSA");
        generator.initialize(2048);
        KeyPair pair = generator.generateKeyPair();
        String pem =
                "-----BEGIN PRIVATE KEY-----\n"
                        + Base64.getEncoder().encodeToString(pair.getPrivate().getEncoded())
                        + "\n-----END PRIVATE KEY-----";
        Instant issued = Instant.parse("2026-01-05T12:34:56Z");
        SnowflakeCredentials credentials =
                SnowflakeCredentials.keyPair("dex.service@example.com", new SecretString(pem));
        String[] parts = credentials.bearer("XY12345", issued).reveal().split("\\.");
        String fingerprint =
                Base64.getEncoder()
                        .encodeToString(
                                MessageDigest.getInstance("SHA-256")
                                        .digest(pair.getPublic().getEncoded()));
        assertEquals("KEYPAIR_JWT", credentials.tokenType());
        JsonNode header = SnowflakeClient.JSON.readTree(Base64.getUrlDecoder().decode(parts[0]));
        assertEquals("RS256", header.required("alg").textValue());
        JsonNode claims = SnowflakeClient.JSON.readTree(Base64.getUrlDecoder().decode(parts[1]));
        String subject = "XY12345.DEX.SERVICE@EXAMPLE.COM";
        assertEquals(subject, claims.required("sub").textValue());
        assertEquals(subject + ".SHA256:" + fingerprint, claims.required("iss").textValue());
        assertEquals(issued.getEpochSecond(), claims.required("iat").longValue());
        assertEquals(issued.plusSeconds(3540).getEpochSecond(), claims.required("exp").longValue());
        Signature signature = Signature.getInstance("SHA256withRSA");
        signature.initVerify(pair.getPublic());
        signature.update((parts[0] + "." + parts[1]).getBytes(StandardCharsets.US_ASCII));
        assertTrue(signature.verify(Base64.getUrlDecoder().decode(parts[2])));
    }

    @Test
    void malformedCredentialErrorsDoNotEchoSecrets() {
        String canary = "synthetic-private-material";
        SnowflakeCredentials credential =
                SnowflakeCredentials.keyPair("DEX", new SecretString(canary));
        Exception invalid =
                assertThrows(
                        IllegalArgumentException.class,
                        () -> credential.bearer("MYORG", Instant.EPOCH));
        assertFalse(invalid.toString().contains(canary));
        assertThrows(
                IllegalArgumentException.class,
                () ->
                        SnowflakeCredentials.programmaticAccessToken(
                                new SecretString("Bearer " + canary)));
    }
}
