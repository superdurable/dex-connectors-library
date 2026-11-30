// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.iflytek;

import com.fasterxml.jackson.annotation.*;

/** ChatCompletion contains one assistant answer and token usage. */
public final class ChatCompletion {
    /** Content is the assistant's nonempty text answer. */
    public final String content;

    /** Model is the model ID selected by the connection. */
    public final String model;

    /** PromptTokens is the number of billed input tokens reported by Spark. */
    public final long promptTokens;

    /** CompletionTokens is the number of billed output tokens reported by Spark. */
    public final long completionTokens;

    /** TotalTokens is the total token count reported by Spark. */
    public final long totalTokens;

    /** Construct the typed ChatCompletion value. */
    @JsonCreator
    public ChatCompletion(
            @JsonProperty("content") String content,
            @JsonProperty("model") String model,
            @JsonProperty("promptTokens") long promptTokens,
            @JsonProperty("completionTokens") long completionTokens,
            @JsonProperty("totalTokens") long totalTokens) {
        this.content = content;
        this.model = model;
        this.promptTokens = promptTokens;
        this.completionTokens = completionTokens;
        this.totalTokens = totalTokens;
    }
}
