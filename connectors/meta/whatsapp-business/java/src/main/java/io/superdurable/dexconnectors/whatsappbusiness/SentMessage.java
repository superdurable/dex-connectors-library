// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import com.fasterxml.jackson.annotation.*;

/** Provider confirmation that Meta accepted a WhatsApp message. */
public final class SentMessage {
    /** Provider-assigned wamid, empty on unsuccessful sends. */
    public final String messageId;

    /** Construct a message confirmation with its provider ID. */
    @JsonCreator
    public SentMessage(@JsonProperty("messageId") String messageId) {
        this.messageId = messageId;
    }
}
