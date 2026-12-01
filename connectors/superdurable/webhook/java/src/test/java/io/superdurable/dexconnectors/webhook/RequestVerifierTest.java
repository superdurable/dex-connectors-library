// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.trigger.TriggerCancellation;
import io.superdurable.dexconnectors.sdk.webhooktrigger.*;

import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.*;

class RequestVerifierTest {
    private static void verify(
            String settings, String key, String time, String body, String... headers)
            throws Exception {
        List<Map.Entry<String, String>> pairs = new ArrayList<>();
        for (int i = 0; i < headers.length; i += 2)
            pairs.add(new AbstractMap.SimpleImmutableEntry<>(headers[i], headers[i + 1]));
        new RequestVerifier(WebhookClient.JSON.readTree(settings))
                .verifyRequest(
                        new WebhookRequest(
                                "/receive",
                                pairs,
                                body.getBytes(StandardCharsets.UTF_8),
                                Instant.parse(time)),
                        new SecretString(key),
                        new TriggerCancellation());
    }

    static final String NOW = "1970-01-01T00:01:00Z";

    @Test
    void rawBodyAndConfiguredSignatureShape() throws Exception {
        for (String[] encoding :
                new String[][] {
                    {"hex", "cebaba593292593b9c411e62ce0d4992e1622a16828737d2af1077fca5333735"},
                    {"base64", "zrq6WTKSWTucQR5izg1JkuFiKhaChzfSrxB3/KUzNzU="}
                }) {
            String config =
                    "{\"signatureEncoding\":\""
                            + encoding[0]
                            + "\",\"signaturePrefix\":\"sha256=\"}";
            String value = "sha256=" + encoding[1];
            verify(config, "test-key", NOW, "{}", "X-Signature-256", value);
            assertThrows(
                    IllegalArgumentException.class,
                    () -> verify(config, "test-key", NOW, "{ }", "X-Signature-256", value));
            assertThrows(
                    IllegalArgumentException.class,
                    () -> verify(config, "test-key", NOW, "{}", "X-Signature-256", encoding[1]));
        }
    }

    @Test
    void rotatedKeysAndTimestampWindow() throws Exception {
        String settings =
                "{\"verification\":\"standardWebhooks\",\"timestampToleranceSeconds\":60}";
        String[] headers = {
            "webhook-id",
            "id",
            "webhook-timestamp",
            "0",
            "webhook-signature",
            "v2,noise v1,junk v1,kxm9qJByO9dPQDEM2zQydQg3kkpbwW3NouRc89sz3eo="
        };
        for (String key : new String[] {"test-key", "whsec_dGVzdC1rZXk="}) {
            verify(settings, key, NOW, "{}", headers);
            for (String timestamp :
                    new String[] {"1970-01-01T00:01:00.000000001Z", "1969-12-31T23:58:59Z"})
                assertThrows(
                        IllegalArgumentException.class,
                        () -> verify(settings, key, timestamp, "{}", headers));
        }
        for (String invalid : new String[] {"", "whsec_%%%%"})
            assertThrows(
                    WebhookVerificationUnavailableException.class,
                    () -> verify(settings, invalid, NOW, "{}", headers));
        assertThrows(
                IllegalArgumentException.class,
                () -> verify(settings, "wrong", NOW, "{}", headers));
    }

    @Test
    void sharedTokenRequiresExactConfiguredHeader() throws Exception {
        String config = "{\"verification\":\"sharedToken\",\"tokenHeader\":\"X-Custom\"}";
        verify(config, "test-key", NOW, "{}", "X-Custom", "test-key");
        assertThrows(
                IllegalArgumentException.class,
                () -> verify(config, "test-key", NOW, "{}", "X-Custom", " test-key"));
        assertThrows(
                IllegalArgumentException.class,
                () -> verify(config, "test-key", NOW, "{}", "X-Webhook-Token", "test-key"));
    }
}
