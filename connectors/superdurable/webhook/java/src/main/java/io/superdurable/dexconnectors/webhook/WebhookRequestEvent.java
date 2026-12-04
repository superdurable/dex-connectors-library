// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.core.*;
import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.annotation.JsonDeserialize;

import java.io.*;
import java.util.*;

/**
 * One verified JSON or form delivery with the configured forwarded headers and UTC receipt time.
 */
@JsonInclude(JsonInclude.Include.NON_EMPTY)
public final class WebhookRequestEvent {
    /** Lowercase media type without parameters. */
    public final String contentType;

    /** Allowlisted headers with canonical names and repeated values joined in arrival order. */
    public final Map<String, String> headers;

    /** Original JSON value before persistence, including literal null. */
    @JsonRawValue public final String jsonBody;

    /** Decoded URL-encoded form values in arrival order. */
    public final Map<String, List<String>> formBody;

    /** UTC RFC 3339 receipt timestamp. */
    public final String receivedAt;

    /** Restore the event fields stored by the durable Trigger inbox. */
    @JsonCreator
    public WebhookRequestEvent(
            @JsonProperty("contentType") String contentType,
            @JsonProperty("headers") Map<String, String> headers,
            @JsonProperty("jsonBody") @JsonDeserialize(using = StoredJson.class) String jsonBody,
            @JsonProperty("formBody") Map<String, List<String>> formBody,
            @JsonProperty("receivedAt") String receivedAt) {
        this.contentType = contentType;
        this.headers = headers == null ? Collections.emptyMap() : headers;
        this.jsonBody =
                "application/json".equals(contentType) && jsonBody == null ? "null" : jsonBody;
        this.formBody = formBody == null ? Collections.emptyMap() : formBody;
        this.receivedAt = receivedAt;
    }

    /** Read stored JSON while preserving the numeric spelling used by binding filters. */
    static final class StoredJson extends JsonDeserializer<String> {
        @Override
        public String deserialize(JsonParser reader, DeserializationContext ctx)
                throws IOException {
            StringWriter text = new StringWriter();
            try (JsonGenerator writer = WebhookClient.JSON.getFactory().createGenerator(text)) {
                int depth = 0;
                do {
                    JsonToken token = reader.currentToken();
                    if (token == null) throw new IOException("Truncated stored webhook JSON");
                    if (token.isNumeric()) writer.writeNumber(reader.getText());
                    else writer.copyCurrentEvent(reader);
                    if (token.isStructStart()) depth++;
                    if (token.isStructEnd()) depth--;
                    if (depth > 0) reader.nextToken();
                } while (depth > 0);
            }
            return text.toString();
        }
    }

    String scalar(JsonPointer pointer) {
        if (jsonBody == null) {
            List<String> values = formBody.get(pointer.getMatchingProperty());
            JsonPointer index = pointer.tail();
            if (values == null
                    || index == null
                    || !index.mayMatchElement()
                    || !index.tail().matches()
                    || index.getMatchingIndex() >= values.size()) return null;
            return values.get(index.getMatchingIndex());
        }
        try (JsonParser parser = WebhookClient.JSON.getFactory().createParser(jsonBody)) {
            parser.nextToken();
            return scalar(parser, pointer);
        } catch (IOException invalid) {
            throw new IllegalArgumentException("Invalid webhook JSON");
        }
    }

    private static String scalar(JsonParser parser, JsonPointer pointer) throws IOException {
        JsonToken token = parser.currentToken();
        if (pointer.matches()) {
            if (token == JsonToken.VALUE_STRING || token.isNumeric() || token.isBoolean())
                return parser.getText();
            parser.skipChildren();
            return null;
        }
        String result = null;
        if (token == JsonToken.START_OBJECT) {
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                boolean match = pointer.matchesProperty(parser.currentName());
                parser.nextToken();
                if (match) result = scalar(parser, pointer.tail());
                else parser.skipChildren();
            }
        } else if (token == JsonToken.START_ARRAY) {
            int index = 0;
            while (parser.nextToken() != JsonToken.END_ARRAY) {
                if (pointer.matchesElement(index++)) result = scalar(parser, pointer.tail());
                else parser.skipChildren();
            }
        }
        return result;
    }
}
