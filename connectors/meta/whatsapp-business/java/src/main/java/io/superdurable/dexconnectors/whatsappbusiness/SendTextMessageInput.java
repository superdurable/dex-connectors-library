// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.node.*;

import java.util.*;

/** Input for sending a WhatsApp text message. */
public final class SendTextMessageInput extends MessageInput {
    /** Numeric registered sender ID. */
    public final String phoneNumberId;

    /** International recipient number without a leading plus. */
    public final String recipient;

    /** Message content of at most 4096 UTF-8 bytes. */
    public final String text;

    /** Construct one text message. */
    @JsonCreator
    public SendTextMessageInput(
            @JsonProperty("phoneNumberId") String phoneNumberId,
            @JsonProperty("recipient") String recipient,
            @JsonProperty("text") String text) {
        this.phoneNumberId = phoneNumberId == null ? "" : phoneNumberId;
        this.recipient = recipient == null ? "" : recipient;
        this.text = text == null ? "" : text;
    }

    String sender() {
        return phoneNumberId;
    }

    ObjectNode payload() {
        if (!validAddress(phoneNumberId, recipient)) return null;
        if (!bounded(text, 4096)) return null;
        ObjectNode body = envelope(recipient, "text");
        body.putObject("text").put("preview_url", false).put("body", text);
        return body;
    }
}
