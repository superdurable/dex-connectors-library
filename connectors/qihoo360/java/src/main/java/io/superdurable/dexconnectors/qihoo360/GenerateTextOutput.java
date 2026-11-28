// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qihoo360;

import com.fasterxml.jackson.annotation.*;

/** Bounded response and provider metadata. */
public final class GenerateTextOutput {
    /** Generated text, possibly partial on truncation. */
    public final String text;

    /** Model reported by the provider. */
    public final String model;

    /** Nonsecret provider completion identifier. */
    public final String responseId;

    /** Provider completion stop reason. */
    public final String finishReason;

    /** Provider token accounting. */
    public final TokenUsage usage;

    /** Construct the GenerateTextOutput wire value. */
    @JsonCreator
    public GenerateTextOutput(
            @JsonProperty("text") String text,
            @JsonProperty("model") String model,
            @JsonProperty("responseId") String responseId,
            @JsonProperty("finishReason") String finishReason,
            @JsonProperty("usage") TokenUsage usage) {
        this.text = text == null ? "" : text;
        this.model = model == null ? "" : model;
        this.responseId = responseId == null ? "" : responseId;
        this.finishReason = finishReason == null ? "" : finishReason;
        this.usage = usage == null ? new TokenUsage(0, 0, 0) : usage;
    }
}
