// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import com.fasterxml.jackson.databind.node.*;

import java.nio.charset.StandardCharsets;

abstract class MessageInput {
    abstract String sender();

    abstract ObjectNode payload();

    static ObjectNode envelope(String recipient, String type) {
        return WhatsAppClient.JSON
                .createObjectNode()
                .put("messaging_product", "whatsapp")
                .put("recipient_type", "individual")
                .put("to", recipient)
                .put("type", type);
    }

    static boolean validAddress(String sender, String recipient) {
        return sender.matches("[0-9]{1,40}") && recipient.matches("[1-9][0-9]{5,14}");
    }

    static boolean bounded(String value, int max) {
        return value != null
                && !value.isEmpty()
                && value.length() <= max
                && StandardCharsets.UTF_8.newEncoder().canEncode(value)
                && value.getBytes(StandardCharsets.UTF_8).length <= max;
    }
}
