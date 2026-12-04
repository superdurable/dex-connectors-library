// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qihoo360;

import com.fasterxml.jackson.annotation.*;

/** Token counts reported by the provider. */
public final class TokenUsage {
    /** Tokens in the request context. */
    public final long promptTokens;

    /** Tokens in the generated response. */
    public final long completionTokens;

    /** Provider-reported total token count. */
    public final long totalTokens;

    /** Construct the TokenUsage wire value. */
    @JsonCreator
    public TokenUsage(
            @JsonProperty("promptTokens") long promptTokens,
            @JsonProperty("completionTokens") long completionTokens,
            @JsonProperty("totalTokens") long totalTokens) {
        this.promptTokens = promptTokens;
        this.completionTokens = completionTokens;
        this.totalTokens = totalTokens;
    }
}
