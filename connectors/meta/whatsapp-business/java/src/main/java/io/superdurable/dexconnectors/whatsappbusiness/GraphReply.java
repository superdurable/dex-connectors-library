// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import com.fasterxml.jackson.core.*;

import io.superdurable.dexconnectors.sdk.FailureKind;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class GraphReply {
    private String id = "", name = "", phone = "", cursor = "";
    private List<BusinessPhoneNumber> numbers;
    private String product = "", firstMessageId = "";
    private int messageCount;
    private long code;

    static GraphReply confirmation(byte[] bytes) {
        GraphReply reply = new GraphReply();
        try {
            reply.parse(bytes, "confirmation");
        } catch (IOException invalid) {
            return null;
        }
        return validMessageId(reply.firstMessageId) ? reply : null;
    }

    static boolean validMessageId(String value) {
        return value != null && value.startsWith("wamid.") && value.length() > 6;
    }

    boolean complete() {
        return messageCount == 1 && "whatsapp".equals(product);
    }

    String messageId() {
        return firstMessageId;
    }

    private boolean transientFailure;

    static PhoneNumbersPage page(byte[] body) throws IOException {
        GraphReply reply = new GraphReply();
        reply.parse(body, "page");
        if (reply.numbers == null
                || reply.numbers.size() > 100
                || !ListPhoneNumbersOperation.validCursor(reply.cursor)) throw invalid();
        for (BusinessPhoneNumber item : reply.numbers)
            if (!item.id.matches("[0-9]{1,40}")
                    || item.verifiedName.isEmpty()
                    || item.displayPhoneNumber.isEmpty()) throw invalid();
        return new PhoneNumbersPage(reply.numbers, reply.cursor);
    }

    static FailureKind retryKind(byte[] body) {
        GraphReply reply = new GraphReply();
        try {
            reply.parse(body, "envelope");
        } catch (IOException malformed) {
            return null;
        }
        long code = reply.code;
        if (code == 4
                || code == 17
                || code == 32
                || code == 341
                || code == 613
                || code == 130429
                || code == 131056
                || (code >= 80000 && code <= 80014)) return FailureKind.RATE_LIMIT;
        return reply.transientFailure ? FailureKind.AVAILABILITY : null;
    }

    private void parse(byte[] bytes, String section) throws IOException {
        try (JsonParser parser =
                WhatsAppClient.JSON
                        .getFactory()
                        .createParser(new String(bytes, StandardCharsets.UTF_8))) {
            parser.nextToken();
            readObject(parser, section);
            if (parser.nextToken() != null) throw invalid();
        }
    }

    private void readObject(JsonParser parser, String section) throws IOException {
        if (parser.currentToken() != JsonToken.START_OBJECT) throw invalid();
        while (parser.nextToken() != JsonToken.END_OBJECT) {
            if (parser.currentToken() != JsonToken.FIELD_NAME) throw invalid();
            String key = section + "." + parser.currentName().toLowerCase(Locale.ROOT);
            JsonToken token = parser.nextToken();
            if (token == JsonToken.VALUE_NULL) {
                if (key.equals("page.data")) numbers = null;
                if (key.equals("confirmation.messages")) {
                    messageCount = 0;
                    firstMessageId = "";
                }
                if (key.equals("envelope.error")) {
                    code = 0;
                    transientFailure = false;
                }
                continue;
            }
            switch (key) {
                case "confirmation.messaging_product":
                    product = stringValue(parser);
                    break;
                case "confirmation.messages":
                    if (token != JsonToken.START_ARRAY) throw invalid();
                    messageCount = 0;
                    firstMessageId = "";
                    while (parser.nextToken() != JsonToken.END_ARRAY) {
                        id = "";
                        if (parser.currentToken() != JsonToken.VALUE_NULL)
                            readObject(parser, "message");
                        if (messageCount++ == 0) firstMessageId = id;
                    }
                    break;
                case "message.id":
                    id = stringValue(parser);
                    break;
                case "page.data":
                    if (token != JsonToken.START_ARRAY) throw invalid();
                    numbers = new ArrayList<>();
                    while (parser.nextToken() != JsonToken.END_ARRAY) {
                        id = name = phone = "";
                        if (parser.currentToken() != JsonToken.VALUE_NULL)
                            readObject(parser, "number");
                        numbers.add(new BusinessPhoneNumber(id, name, phone));
                    }
                    break;
                case "page.paging":
                    readObject(parser, "paging");
                    break;
                case "paging.cursors":
                    readObject(parser, "cursors");
                    break;
                case "cursors.after":
                    cursor = stringValue(parser);
                    break;
                case "number.id":
                    id = stringValue(parser);
                    break;
                case "number.verified_name":
                    name = stringValue(parser);
                    break;
                case "number.display_phone_number":
                    phone = stringValue(parser);
                    break;
                case "envelope.error":
                    readObject(parser, "error");
                    break;
                case "error.code":
                    if (token != JsonToken.VALUE_NUMBER_INT) throw invalid();
                    code = parser.getLongValue();
                    break;
                case "error.is_transient":
                    transientFailure = parser.getBooleanValue();
                    break;
                default:
                    parser.skipChildren();
            }
        }
    }

    private static String stringValue(JsonParser parser) throws IOException {
        if (parser.currentToken() != JsonToken.VALUE_STRING) throw invalid();
        return parser.getText();
    }

    private static IOException invalid() {
        return new IOException("Invalid Meta Graph response");
    }
}
