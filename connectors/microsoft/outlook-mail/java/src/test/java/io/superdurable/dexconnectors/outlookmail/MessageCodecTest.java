// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import java.io.IOException;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

final class MessageCodecTest {
    @Test
    void matchesRecordedSearchRequestsAndSuccessfulResultShapes() throws Exception {
        int compared = 0;
        for (JsonNode scenario : recordedScenarios()) {
            if (!"searched".equals(scenario.path("expected").path("branch").asText())) continue;
            SearchMessagesInput input = MessageResults.JSON.treeToValue(scenario.path("input"), SearchMessagesInput.class);
            MessageRequests.Search request = MessageRequests.search(input);
            JsonNode exchange = scenario.path("exchanges").get(0);
            if (request.cursor == null) {
                assertEquals("/me" + request.path, exchange.path("path").asText());
                JsonNode query = exchange.path("query");
                assertEquals(query.size(), request.query.size());
                request.query.forEach((key, value) -> assertEquals(value, query.path(key).path(0).asText(), key));
            } else {
                assertEquals(input.pageCursor, request.cursor.toString());
                assertEquals("/v1.0" + exchange.path("path").asText(), request.cursor.getPath());
                assertEquals(exchange.path("query"), serialized(cursorQuery(request.cursor.getRawQuery())));
            }
            assertEquals(scenario.path("expected").path("output"),
                    serialized(MessageResults.page(request.folder, bytes(exchange.path("body").asText()))));
            compared++;
        }
        assertTrue(compared >= 2);
    }

    @Test
    void matchesRecordedReadsAndRejectsMalformedRecordedResponses() throws Exception {
        int successfulReads = 0;
        int rejectedResponses = 0;
        for (JsonNode scenario : recordedScenarios()) {
            String operation = scenario.path("operation").asText();
            String branch = scenario.path("expected").path("branch").asText();
            if ("getMessage".equals(operation) && "found".equals(branch)) {
                GetMessageInput input = MessageResults.JSON.treeToValue(scenario.path("input"), GetMessageInput.class);
                JsonNode exchange = scenario.path("exchanges").get(0);
                assertEquals(exchange.path("path").asText(), "/me/messages/" + MessageRequests.messageId(input.messageId));
                assertEquals(exchange.path("query").path("$select").path(0).asText(),
                        MessageRequests.messageProperties().get("$select"));
                Message actual = MessageResults.message(bytes(exchange.path("body").asText()));
                if (actual.hasAttachments) {
                    JsonNode listed = scenario.path("exchanges").get(1);
                    assertEquals(exchange.path("path").asText() + "/attachments", listed.path("path").asText());
                    assertEquals(listed.path("query").path("$select").path(0).asText(),
                            MessageRequests.attachmentProperties().get("$select"));
                    actual = MessageResults.withAttachments(actual, bytes(listed.path("body").asText()));
                }
                assertEquals(scenario.path("expected").path("output"), serialized(actual));
                assertEquals(serialized(actual), serialized(MessageResults.JSON.treeToValue(serialized(actual), Message.class)));
                successfulReads++;
            }
            if ("invalidResponse".equals(branch) && ("searchMessages".equals(operation) || "getMessage".equals(operation))) {
                byte[] body = bytes(scenario.path("exchanges").get(0).path("body").asText());
                if ("searchMessages".equals(operation)) assertThrows(IOException.class, () -> MessageResults.page("inbox", body));
                else assertThrows(IOException.class, () -> MessageResults.message(body));
                rejectedResponses++;
            }
        }
        assertTrue(successfulReads > 0);
        assertTrue(rejectedResponses > 0);
    }

    @Test
    void rejectsCursorOriginAndPathChangesAndEscapesODataStrings() {
        String collection = "/v1.0/me/mailFolders/inbox/messages?$skip=10";
        for (String invalid : new String[]{
                "https://example.com" + collection, "http://graph.microsoft.com" + collection,
                "https://graph.microsoft.com:443" + collection, "https://name@graph.microsoft.com" + collection,
                "https://graph.microsoft.com/v1.0/me/%2E%2E/messages", "https://graph.microsoft.com/beta/me/messages",
                "https://graph.microsoft.com/v1.0/me/drive/root/children", "https://graph.microsoft.com" + collection + "#fragment"
        }) {
            assertThrows(IllegalArgumentException.class, () -> MessageRequests.nextPage(invalid), invalid);
        }
        SearchMessagesInput filters = new SearchMessagesInput(" Archive ", "o'brien@example.com", "Customer's order",
                "2026-01-01T04:00:00.123+04:00", "2026-01-01T04:01:00+04:00", true, 0, "");
        MessageRequests.Search request = MessageRequests.search(filters);
        assertEquals("archive", request.folder);
        assertEquals("receivedDateTime ge 2026-01-01T00:00:00Z and receivedDateTime lt 2026-01-01T00:01:00Z"
                + " and from/emailAddress/address eq 'o''brien@example.com' and isRead eq false"
                + " and contains(subject,'Customer''s order')", request.query.get("$filter"));
        SearchMessagesInput cursor = new SearchMessagesInput("inbox", "bad address", "bad\nsubject",
                "bad timestamp", null, true, 999, "https://graph.microsoft.com" + collection);
        assertEquals("$skip=10", MessageRequests.search(cursor).cursor.getRawQuery());
    }

    @Test
    void acceptsBareInternationalAndLiteralAddressesAndRejectsDisplayNames() {
        for (String accepted : new String[]{"⭐@example.com", "name@[127.0.0.1]", "name@[::1]"}) {
            SearchMessagesInput input = new SearchMessagesInput(null, accepted, null, null, null, false, 0, null);
            assertTrue(MessageRequests.search(input).query.get("$filter").endsWith("'" + accepted + "'"));
        }
        for (String rejected : new String[]{"Jane <jane@example.com>", "a..b@example.com", "name@[127.0.0.999]"}) {
            SearchMessagesInput input = new SearchMessagesInput(null, rejected, null, null, null, false, 0, null);
            assertThrows(IllegalArgumentException.class, () -> MessageRequests.search(input));
        }
    }

    @Test
    void extractsHtmlKeepsTimePrecisionAndReturnsOnlyAttachmentMetadata() throws Exception {
        Message message = MessageResults.message(bytes("{\"id\":\"msg\",\"hasAttachments\":true,"
                + "\"receivedDateTime\":\"2026-01-01T05:30:00.120340100+05:30\",\"isDraft\":true,"
                + "\"sentDateTime\":\"2026-01-01T00:00:10Z\",\"body\":{\"contentType\":\"HTML\",\"content\":"
                + "\"<html><head><style>unused</style></head><body><p>Hello &amp; you</p>"
                + "<script>ignored()</script><p>World</p></body></html>\"}}"));
        assertEquals("Hello & you\nWorld", message.text);
        assertEquals("html", message.textSource);
        assertEquals("2026-01-01T00:00:00.1203401Z", message.receivedAt);
        assertFalse(serialized(message).has("sentAt"));
        Message listed = MessageResults.withAttachments(message, bytes("{\"value\":[{\"id\":\"a\","
                + "\"name\":\"contract.pdf\",\"contentType\":\"application/pdf\",\"size\":123,\"contentBytes\":\"ignored\"},"
                + "{\"id\":\"b\",\"name\":\"Original\",\"@odata.type\":\"#microsoft.graph.itemAttachment\"},"
                + "{\"id\":\"c\",\"name\":\"Link\",\"@odata.type\":\"#microsoft.graph.referenceAttachment\"}],"
                + "\"@odata.nextLink\":\"provider continuation\"}"));
        assertEquals("file", listed.attachments.get(0).kind);
        assertEquals("item", listed.attachments.get(1).kind);
        assertEquals("reference", listed.attachments.get(2).kind);
        assertTrue(listed.isAttachmentListTruncated);
        assertFalse(serialized(listed).path("attachments").get(0).has("contentBytes"));
        assertThrows(IOException.class, () -> MessageResults.withAttachments(message,
                bytes("{\"value\":[{\"id\":\"a\",\"size\":-1}]}")));
    }

    @Test
    void boundsTextOnAUnicodeBoundaryAndRejectsAnInvalidNextPage() throws Exception {
        StringBuilder content = new StringBuilder("A");
        for (int index = 0; index < 32_768; index++) content.append('é');
        byte[] body = MessageResults.JSON.writeValueAsBytes(MessageResults.JSON.createObjectNode()
                .put("id", "msg").set("body", MessageResults.JSON.createObjectNode().put("content", content.toString())));
        Message message = MessageResults.message(body);
        assertTrue(message.isTextTruncated);
        assertEquals(65_535, bytes(message.text).length);
        assertTrue(message.text.endsWith("é"));
        assertThrows(IOException.class, () -> MessageResults.page("inbox",
                bytes("{\"value\":[],\"@odata.nextLink\":\"https://example.com/v1.0/me/messages\"}")));
    }

    private static JsonNode recordedScenarios() throws IOException {
        return MessageResults.JSON.readTree(Paths.get(System.getProperty("outlook.conformance.fixture")).toFile()).path("scenarios");
    }

    private static Map<String, List<String>> cursorQuery(String query) throws IOException {
        Map<String, List<String>> values = new LinkedHashMap<>();
        for (String pair : query.split("&")) {
            String[] parameter = pair.split("=", 2);
            String key = URLDecoder.decode(parameter[0], "UTF-8");
            String value = parameter.length == 2 ? URLDecoder.decode(parameter[1], "UTF-8") : "";
            values.computeIfAbsent(key, ignored -> new ArrayList<>()).add(value);
        }
        return values;
    }

    private static JsonNode serialized(Object value) throws IOException {
        return MessageResults.JSON.readTree(MessageResults.JSON.writeValueAsBytes(value));
    }

    private static byte[] bytes(String input) {
        return input.getBytes(StandardCharsets.UTF_8);
    }
}
