// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.iflytek;

import com.fasterxml.jackson.annotation.*;

/** CreateChatCompletionInput contains one bounded user prompt. */
public final class CreateChatCompletionInput {
    /** Prompt is nonempty UTF-8 text of at most 2000 characters. */
    public final String prompt;

    /** Construct the typed CreateChatCompletionInput value. */
    @JsonCreator
    public CreateChatCompletionInput(@JsonProperty("prompt") String prompt) {
        this.prompt = prompt;
    }
}
