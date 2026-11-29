// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cohere;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ChatInput selects a model and a text conversation for one generation. */
public final class ChatInput {
    /** Model is a Cohere Chat model ID. */
    @JsonProperty("model")
    public final String model;

    /** Messages are chronological text messages. */
    @JsonProperty("messages")
    public final List<ChatMessage> messages;

    /** MaxTokens limits generated output tokens; zero uses the model default. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    @JsonProperty("max_tokens")
    public final long maxTokens;

    /** Construct ChatInput from its wire fields. */
    @JsonCreator
    public ChatInput(
            @JsonProperty("model") String model,
            @JsonProperty("messages") List<ChatMessage> messages,
            @JsonProperty("max_tokens") long maxTokens) {
        this.model = model == null ? "" : model;
        this.messages = messages == null ? Collections.emptyList() : messages;
        this.maxTokens = maxTokens;
    }
}
