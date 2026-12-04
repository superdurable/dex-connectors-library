// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rabbitmq;

import com.fasterxml.jackson.core.*;

import java.io.*;
import java.nio.charset.StandardCharsets;

final class ManagementReply {
    enum Kind {
        METRICS,
        PUBLISH,
        REFUSAL
    }

    String host = "", name = "", error = "";
    String state;
    Long messages, consumers;
    Boolean routed;

    static ManagementReply read(byte[] body, Kind kind) throws IOException {
        ManagementReply result = new ManagementReply();
        try (JsonParser json =
                RabbitMQClient.JSON.createParser(new String(body, StandardCharsets.UTF_8))) {
            if (json.nextToken() != JsonToken.START_OBJECT)
                throw new IOException("Expected Management API object");
            while (json.nextToken() == JsonToken.FIELD_NAME) {
                String field = json.currentName();
                JsonToken token = json.nextToken();
                if (field.equalsIgnoreCase("vhost") && kind == Kind.METRICS)
                    result.host = text(json, result.host);
                else if (field.equalsIgnoreCase("name") && kind == Kind.METRICS)
                    result.name = text(json, result.name);
                else if (field.equalsIgnoreCase("state") && kind == Kind.METRICS)
                    result.state = text(json, null);
                else if (field.equalsIgnoreCase("messages") && kind == Kind.METRICS)
                    result.messages = count(json);
                else if (field.equalsIgnoreCase("consumers") && kind == Kind.METRICS)
                    result.consumers = count(json);
                else if (field.equalsIgnoreCase("error") && kind == Kind.REFUSAL)
                    result.error = text(json, result.error);
                else if (field.equalsIgnoreCase("routed") && kind == Kind.PUBLISH) {
                    if (token == JsonToken.VALUE_NULL) result.routed = null;
                    else if (token == JsonToken.VALUE_TRUE || token == JsonToken.VALUE_FALSE)
                        result.routed = json.getBooleanValue();
                    else throw new IOException("Invalid RabbitMQ routing flag");
                } else json.skipChildren();
            }
            if (json.currentToken() != JsonToken.END_OBJECT || json.nextToken() != null)
                throw new IOException("Invalid Management API response");
        }
        return result;
    }

    private static String text(JsonParser json, String fallback) throws IOException {
        if (json.currentToken() == JsonToken.VALUE_NULL) return fallback;
        if (json.currentToken() != JsonToken.VALUE_STRING)
            throw new IOException("Expected RabbitMQ string");
        return json.getText();
    }

    private static Long count(JsonParser json) throws IOException {
        if (json.currentToken() == JsonToken.VALUE_NULL) return null;
        if (json.currentToken() != JsonToken.VALUE_NUMBER_INT)
            throw new IOException("Expected RabbitMQ integer");
        return json.getLongValue();
    }
}
