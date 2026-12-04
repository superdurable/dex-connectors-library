// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cohere;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ChatOutput contains the provider reply and completion reason. */
public final class ChatOutput {
    /** ID is the provider response identifier. */
    @JsonProperty("id")
    public final String id;

    /** Text is the concatenated text content. */
    @JsonProperty("text")
    public final String text;

    /** FinishReason identifies why generation stopped. */
    @JsonProperty("finishReason")
    public final String finishReason;

    /** Construct ChatOutput from its wire fields. */
    @JsonCreator
    public ChatOutput(
            @JsonProperty("id") String id,
            @JsonProperty("text") String text,
            @JsonProperty("finishReason") String finishReason) {
        this.id = id == null ? "" : id;
        this.text = text == null ? "" : text;
        this.finishReason = finishReason == null ? "" : finishReason;
    }
}
