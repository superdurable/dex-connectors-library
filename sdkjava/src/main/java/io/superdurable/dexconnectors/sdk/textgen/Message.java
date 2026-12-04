// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sdk.textgen;

import com.fasterxml.jackson.annotation.*;

/** One text-only conversation turn. */
public final class Message {
    /** Sender role, either user or assistant. */
    public final String role;

    /** Nonempty message text. */
    public final String text;

    /**
     * Construct the conversation turn.
     *
     * @param role Sender role, either user or assistant.
     * @param text Nonempty message text.
     */
    @JsonCreator
    public Message(@JsonProperty("role") String role, @JsonProperty("text") String text) {
        this.role = role == null ? "" : role;
        this.text = text == null ? "" : text;
    }
}
