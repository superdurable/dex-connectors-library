// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.trigger.TriggerCancellation;
import io.superdurable.dexconnectors.sdk.webhooktrigger.*;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.Duration;
import java.time.Instant;
import java.util.Base64;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Verifies incoming webhook signatures against the credential resolved for each request. */
public final class RequestVerifier implements WebhookRequestVerifier<SecretString> {
    private final String scheme, signatureHeader, signaturePrefix, signatureEncoding, tokenHeader;
    private final Duration tolerance;

    /**
     * Use connection settings and their manifest defaults. Invalid settings fail at construction.
     */
    public RequestVerifier(JsonNode config) {
        if (config == null || !config.isObject())
            throw new IllegalArgumentException("Expected webhook connection settings");
        WebhookClient.validateConfig(config);
        scheme = setting(config, "verification", "hmacSha256");
        signatureHeader = setting(config, "signatureHeader", "X-Signature-256").trim();
        signaturePrefix = setting(config, "signaturePrefix", "");
        signatureEncoding = setting(config, "signatureEncoding", "hex");
        tokenHeader = setting(config, "tokenHeader", "X-Webhook-Token").trim();
        long seconds = config.path("timestampToleranceSeconds").asLong();
        tolerance = Duration.ofSeconds(seconds == 0 ? 300 : seconds);
    }

    private static String setting(JsonNode config, String name, String fallback) {
        String value = config.path(name).asText("");
        return value.isEmpty() ? fallback : value;
    }

    @Override
    public void verifyRequest(
            WebhookRequest request, SecretString credentials, TriggerCancellation cancellation)
            throws Exception {
        String secret = credentials.reveal();
        if (secret.isEmpty()) throw new WebhookVerificationUnavailableException(null);
        if ("standardWebhooks".equals(scheme)) {
            verifyStandard(request, secret);
            return;
        }
        if ("sharedToken".equals(scheme)) {
            String token = request.header(tokenHeader);
            MessageDigest hash = MessageDigest.getInstance("SHA-256");
            if (token != null
                    && MessageDigest.isEqual(
                            hash.digest(token.getBytes(StandardCharsets.UTF_8)),
                            hash.digest(secret.getBytes(StandardCharsets.UTF_8)))) return;
        } else {
            String encoded = request.header(signatureHeader);
            if (encoded != null && encoded.trim().startsWith(signaturePrefix)) {
                encoded = encoded.trim().substring(signaturePrefix.length());
                Mac mac = Mac.getInstance("HmacSHA256");
                mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
                byte[] candidate =
                        "base64".equals(signatureEncoding) ? base64(encoded) : hex(encoded);
                if (MessageDigest.isEqual(mac.doFinal(request.getBody()), candidate)) return;
            }
        }
        throw new IllegalArgumentException("Webhook authentication failed");
    }

    private void verifyStandard(WebhookRequest request, String secret) throws Exception {
        byte[] key;
        try {
            key = SendEventOperation.signingKey(secret);
        } catch (IllegalArgumentException malformed) {
            throw new WebhookVerificationUnavailableException(null);
        }
        String id = request.header("webhook-id"),
                stamp = request.header("webhook-timestamp"),
                signatures = request.header("webhook-signature");
        if (id == null
                || id.isEmpty()
                || stamp == null
                || signatures == null
                || !stamp.matches("[+-]?[0-9]+"))
            throw new IllegalArgumentException("Invalid Standard Webhooks headers");
        Instant sent;
        try {
            sent = Instant.ofEpochSecond(Long.parseLong(stamp));
        } catch (java.time.DateTimeException | NumberFormatException invalid) {
            throw new IllegalArgumentException("Invalid webhook timestamp");
        }
        if (Duration.between(sent, request.getReceivedAt()).abs().compareTo(tolerance) > 0)
            throw new IllegalArgumentException("Webhook timestamp outside tolerance");
        byte[] expected = SendEventOperation.standardSignature(key, id, stamp, request.getBody());
        for (String entry : signatures.split("\\s+")) {
            if (entry.startsWith("v1,")
                    && MessageDigest.isEqual(expected, base64(entry.substring(3)))) return;
        }
        throw new IllegalArgumentException("No matching webhook signature");
    }

    private static byte[] base64(String encoded) {
        String value = encoded.replace("\r", "").replace("\n", "");
        if (value.length() % 4 != 0) return new byte[0];
        try {
            return Base64.getDecoder().decode(value);
        } catch (IllegalArgumentException malformed) {
            return new byte[0];
        }
    }

    private static byte[] hex(String encoded) {
        if (encoded.length() != 64 || !encoded.matches("[a-fA-F0-9]{64}")) return new byte[0];
        byte[] digest = new byte[32];
        for (int i = 0; i < digest.length; i++)
            digest[i] = (byte) Integer.parseInt(encoded.substring(2 * i, 2 * i + 2), 16);
        return digest;
    }
}
