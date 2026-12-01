// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sdk.textgen;

import com.fasterxml.jackson.annotation.*;

/** Token counts for one request. Unreported counts default to zero. */
public final class Usage {
    /** Prompt tokens including cached input. */
    public final long inputTokens;

    /** Cached subset of prompt tokens. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long cachedInputTokens;

    /** Generated tokens including reasoning. */
    public final long outputTokens;

    /** Reasoning subset of generated tokens. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long reasoningTokens;

    /** Reported or calculated total. */
    public final long totalTokens;

    /**
     * Construct the token counts.
     *
     * @param inputTokens Prompt tokens including cached input.
     * @param cachedInputTokens Cached subset of prompt tokens.
     * @param outputTokens Generated tokens including reasoning.
     * @param reasoningTokens Reasoning subset of generated tokens.
     * @param totalTokens Reported or calculated total.
     */
    @JsonCreator
    public Usage(
            @JsonProperty("inputTokens") long inputTokens,
            @JsonProperty("cachedInputTokens") long cachedInputTokens,
            @JsonProperty("outputTokens") long outputTokens,
            @JsonProperty("reasoningTokens") long reasoningTokens,
            @JsonProperty("totalTokens") long totalTokens) {
        this.inputTokens = inputTokens;
        this.cachedInputTokens = cachedInputTokens;
        this.outputTokens = outputTokens;
        this.reasoningTokens = reasoningTokens;
        this.totalTokens = totalTokens;
    }

    /**
     * Validate token counts and fill an unreported total using input and output tokens.
     *
     * @return validated usage with the total filled in
     */
    public Usage complete() {
        if (inputTokens < 0
                || cachedInputTokens < 0
                || outputTokens < 0
                || reasoningTokens < 0
                || totalTokens < 0)
            throw new IllegalArgumentException("provider reported negative token usage");
        if (totalTokens != 0) return this;
        return new Usage(
                inputTokens,
                cachedInputTokens,
                outputTokens,
                reasoningTokens,
                Math.addExact(inputTokens, outputTokens));
    }
}
