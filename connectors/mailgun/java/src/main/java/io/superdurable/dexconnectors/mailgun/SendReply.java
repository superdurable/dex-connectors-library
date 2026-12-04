// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import com.fasterxml.jackson.core.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;

final class SendReply {
    private final Map<String, String> fields;

    private SendReply(Map<String, String> fields) {
        this.fields = fields;
    }

    // Go compares raw JSON values, including whitespace inside empty arrays and objects.
    static SendReply parse(byte[] body) throws IOException {
        String source = new String(body, StandardCharsets.UTF_8);
        Map<String, String> fields = new HashMap<>();
        try (JsonParser parser = MailgunClient.JSON.getFactory().createParser(source)) {
            if (parser.nextToken() != JsonToken.START_OBJECT) return null;
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String name = parser.currentName();
                JsonToken token = parser.nextToken();
                int start = (int) parser.currentTokenLocation().getCharOffset();
                if (token == JsonToken.VALUE_STRING) parser.finishToken();
                else parser.skipChildren();
                fields.put(
                        name,
                        source.substring(start, (int) parser.currentLocation().getCharOffset()));
            }
            if (parser.currentToken() != JsonToken.END_OBJECT || parser.nextToken() != null)
                return null;
        }
        return new SendReply(fields);
    }

    static boolean refuses(int status, byte[] bytes) {
        if (!Arrays.asList(400, 401, 403, 404, 411, 413, 414, 415, 422).contains(status))
            return false;
        try {
            SendReply reply = parse(bytes);
            if (reply == null) return false;
            Map<String, String> fields = reply.fields;
            if ("true".equals(fields.get("accepted")) || "true".equals(fields.get("success")))
                return false;
            for (String key : new String[] {"id", "content", "data"})
                if (!Arrays.asList(null, "null", "{}").contains(fields.get(key))) return false;
            for (String key : new String[] {"error", "errors", "message"})
                if (!Arrays.asList(null, "null", "\"\"", "[]", "{}").contains(fields.get(key)))
                    return true;
            return false;
        } catch (IOException malformed) {
            return false;
        }
    }

    static String confirmedId(byte[] bytes) throws IOException {
        String id = "";
        try (JsonParser parser =
                MailgunClient.JSON
                        .getFactory()
                        .createParser(new String(bytes, StandardCharsets.UTF_8))) {
            MailboxPages.require(parser.nextToken() == JsonToken.START_OBJECT);
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String key = parser.currentName();
                parser.nextToken();
                if ("id".equals(MailboxPages.fieldName(key))) id = MailboxPages.string(parser, id);
                else parser.skipChildren();
            }
            MailboxPages.require(
                    parser.currentToken() == JsonToken.END_OBJECT && parser.nextToken() == null);
        }
        MailboxPages.require(
                id.startsWith("<")
                        && id.endsWith(">")
                        && id.length() >= 3
                        && MessageForm.line(id, 255));
        return id;
    }
}
