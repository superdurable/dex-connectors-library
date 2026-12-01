// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.trigger.*;
import io.superdurable.dexconnectors.sdk.webhooktrigger.*;

import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.*;

class RequestEventDecoderTest {
    private static WebhookRequest request(String type, String text, String... pairs) {
        List<Map.Entry<String, String>> headers = new ArrayList<>();
        headers.add(new AbstractMap.SimpleImmutableEntry<>("Content-Type", type));
        for (int i = 0; i < pairs.length; i += 2)
            headers.add(new AbstractMap.SimpleImmutableEntry<>(pairs[i], pairs[i + 1]));
        return new WebhookRequest(
                "/receive", headers, text.getBytes(StandardCharsets.UTF_8), Instant.EPOCH);
    }

    @Test
    void preservesIdentityAndFilterAcrossDurableSerialization() throws Exception {
        RequestEventDecoder decoder =
                new RequestEventDecoder(
                        WebhookClient.JSON.readTree(
                                "{\"eventIdHeader\":\"X-Id\",\"eventIdPointer\":\"/a~1b/0\",\"forwardedHeaders\":[\"X-REGION\"]}"));
        String json = "{\"a/b\":[1.02100E+14],\"a~b\":true}";
        TriggerEvent<WebhookRequestEvent> event =
                decoder.decodeEvent(
                        request(
                                "Application/JSON; charset=\"UTF-8\"",
                                json,
                                "X-Region",
                                "one",
                                "X-Region",
                                "two",
                                "Cookie",
                                "secret"));
        assertEquals("1.02100E+14", event.getId());
        byte[] inbox =
                io.superdurable.dexconnectors.sdk.projectconfig.TriggerEventCodec
                        .encodeTriggerEvent(event, null);
        TriggerEvent<WebhookRequestEvent> replayed =
                io.superdurable.dexconnectors.sdk.projectconfig.TriggerEventCodec
                        .decodeTriggerEvent(
                                inbox,
                                (text, bytes) ->
                                        WebhookClient.JSON.readValue(
                                                bytes, WebhookRequestEvent.class));
        assertTrue(
                RequestEventDecoder.bindingFilter(
                                "/a~1b/0", Collections.singletonList("1.02100E+14"))
                        .acceptsEvent(replayed));
        String stored = WebhookClient.JSON.writeValueAsString(event.getPayload());
        WebhookRequestEvent read = WebhookClient.JSON.readValue(stored, WebhookRequestEvent.class);
        assertEquals(Collections.singletonMap("X-Region", "one, two"), read.headers);
        TriggerEvent<WebhookRequestEvent> restored =
                new TriggerEvent<>(event.getId(), event.getOccurredAt(), read);
        assertTrue(
                RequestEventDecoder.bindingFilter(
                                "/a~1b/0", Collections.singletonList("1.02100E+14"))
                        .acceptsEvent(restored));
        assertTrue(
                RequestEventDecoder.bindingFilter("/a~0b", Collections.singletonList("true"))
                        .acceptsEvent(restored));
        assertFalse(
                RequestEventDecoder.bindingFilter(
                                "/a~1b/00", Collections.singletonList("1.02100E+14"))
                        .acceptsEvent(restored));
        assertEquals(
                "header",
                decoder.decodeEvent(request("application/json", "{}", "x-id", "header")).getId());
        assertThrows(
                IllegalArgumentException.class,
                () ->
                        decoder.decodeEvent(
                                request("application/json", json, "X-Id", "space invalid")));
    }

    @Test
    void formDigestAndInvalidBodies() throws Exception {
        RequestEventDecoder form =
                new RequestEventDecoder(
                        WebhookClient.JSON.readTree("{\"eventIdPointer\":\"/name/1\"}"));
        TriggerEvent<WebhookRequestEvent> event =
                form.decodeEvent(
                        request("application/x-www-form-urlencoded", "name=a+b&name=c%2Bd"));
        assertEquals("c+d", event.getId());
        assertTrue(
                RequestEventDecoder.bindingFilter("/name/0", Collections.singletonList("a b"))
                        .acceptsEvent(event));
        RequestEventDecoder plain = new RequestEventDecoder(WebhookClient.JSON.createObjectNode());
        TriggerEvent<WebhookRequestEvent> literal =
                plain.decodeEvent(request("application/json", "null"));
        assertEquals(
                "74234e98afe7498fb5daf1f36ac2d78acc339464f950703b8c019892f982b90b",
                literal.getId());
        WebhookRequestEvent stored =
                WebhookClient.JSON.readValue(
                        WebhookClient.JSON.writeValueAsBytes(literal.getPayload()),
                        WebhookRequestEvent.class);
        assertEquals("null", stored.jsonBody);
        for (String[] item :
                new String[][] {
                    {"application/json", "{}{}"},
                    {"application/json", ""},
                    {"application/x-www-form-urlencoded", "a=%x"},
                    {"application/x-www-form-urlencoded", "a=b;c=d"},
                    {"text/plain", "{}"}
                })
            assertThrows(
                    IllegalArgumentException.class,
                    () -> plain.decodeEvent(request(item[0], item[1])));
        assertThrows(
                IllegalArgumentException.class,
                () -> RequestEventDecoder.bindingFilter("/a~3", Collections.singletonList("x")));
    }
}
