// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;

import org.junit.jupiter.api.Test;

import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.util.*;

class RequestBoundaryTest {
    @Test
    void restrictsTheConnectionOriginAndTransportHeaders() {
        URI base = URI.create("https://api.example.test/v1");
        assertEquals(
                "https://api.example.test:443/v1/items",
                RequestPlan.create(
                                new SendRequestInput(
                                        "GET",
                                        null,
                                        "https://api.example.test:443/v1/items",
                                        null,
                                        null,
                                        null,
                                        null),
                                base,
                                64)
                        .target);
        assertThrows(
                IllegalArgumentException.class,
                () ->
                        RequestPlan.create(
                                new SendRequestInput(
                                        "GET",
                                        null,
                                        "https://other.example.test/v1/items",
                                        null,
                                        null,
                                        null,
                                        null),
                                base,
                                64));
        assertThrows(
                IllegalArgumentException.class,
                () ->
                        RequestPlan.create(
                                new SendRequestInput(
                                        "GET",
                                        "/items",
                                        null,
                                        null,
                                        Collections.singletonMap("aUtHoRiZaTiOn", "arbitrary"),
                                        null,
                                        null),
                                base,
                                64));
    }

    @Test
    void boundsUtf8AndRedactsBeforeEncodingBinaryResponses() {
        byte[] cut = {(byte) 'a', (byte) 0xe2, (byte) 0x82};
        SendRequestOutput truncated =
                new HttpExchange(200, ProviderHttpHeaders.EMPTY, cut, true)
                        .output(Collections.emptyList());
        assertEquals("a", truncated.body);
        assertTrue(truncated.bodyTruncated);
        assertFalse(truncated.bodyIsBase64);

        String token = "fixture-access-token";
        byte[] body = ("x" + token).getBytes(StandardCharsets.UTF_8);
        body[0] = (byte) 0xff;
        SendRequestOutput binary =
                new HttpExchange(200, ProviderHttpHeaders.EMPTY, body, false)
                        .output(Collections.singletonList(token));
        assertTrue(binary.bodyIsBase64);
        byte[] marker = "[REDACTED]".getBytes(StandardCharsets.UTF_8);
        byte[] expected = new byte[marker.length + 1];
        expected[0] = (byte) 0xff;
        System.arraycopy(marker, 0, expected, 1, marker.length);
        assertArrayEquals(expected, Base64.getDecoder().decode(binary.body));
    }
}
