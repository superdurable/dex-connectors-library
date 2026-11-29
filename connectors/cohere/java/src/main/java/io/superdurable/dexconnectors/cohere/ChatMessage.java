// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cohere;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ChatMessage is one text message in chronological order. */
public final class ChatMessage {
    /** Role is system, user, or assistant. */
    @JsonProperty("role")
    public final String role;

    /** Content is the nonempty message text. */
    @JsonProperty("content")
    public final String content;

    /** Construct ChatMessage from its wire fields. */
    @JsonCreator
    public ChatMessage(@JsonProperty("role") String role, @JsonProperty("content") String content) {
        this.role = role == null ? "" : role;
        this.content = content == null ? "" : content;
    }
}
