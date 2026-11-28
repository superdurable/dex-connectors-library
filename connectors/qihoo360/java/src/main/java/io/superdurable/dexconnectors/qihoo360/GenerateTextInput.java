// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qihoo360;

import com.fasterxml.jackson.annotation.*;

/** Prompt and token budget for one completion. */
public final class GenerateTextInput {
    /** Nonempty user prompt, at most 64 KiB of UTF-8. */
    public final String prompt;

    /** Maximum output tokens, from one to 4096. Zero selects 1024. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long maxOutputTokens;

    /** Construct the GenerateTextInput wire value. */
    @JsonCreator
    public GenerateTextInput(
            @JsonProperty("prompt") String prompt,
            @JsonProperty("maxOutputTokens") long maxOutputTokens) {
        this.prompt = prompt == null ? "" : prompt;
        this.maxOutputTokens = maxOutputTokens;
    }
}
