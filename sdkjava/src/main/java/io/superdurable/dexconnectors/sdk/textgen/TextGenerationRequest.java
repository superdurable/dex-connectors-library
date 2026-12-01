// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sdk.textgen;

import com.fasterxml.jackson.annotation.*;

import java.util.Collections;
import java.util.List;

/** Portable generateText input. */
public final class TextGenerationRequest {
    /** Model override. Blank uses the connection model. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String model;

    /** Optional system instructions. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String instructions;

    /** Ordered conversation containing at least one turn. */
    public final List<Message> messages;

    /** Optional object schema. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final StructuredOutput structuredOutput;

    /** Output token budget. Zero selects the provider default. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long maxOutputTokens;

    /** Sampling temperature. Explicit zero is distinct from omission. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Double temperature;

    /** Optional reasoning effort subject to the model rules. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String reasoningEffort;

    /**
     * Construct the provider-neutral query input.
     *
     * @param model Model override. Blank uses the connection model.
     * @param instructions Optional system instructions.
     * @param messages Ordered conversation containing at least one turn.
     * @param structuredOutput Optional object schema.
     * @param maxOutputTokens Output token budget. Zero selects the provider default.
     * @param temperature Sampling temperature. Explicit zero is distinct from omission.
     * @param reasoningEffort Optional reasoning effort subject to the model rules.
     */
    @JsonCreator
    public TextGenerationRequest(
            @JsonProperty("model") String model,
            @JsonProperty("instructions") String instructions,
            @JsonProperty("messages") List<Message> messages,
            @JsonProperty("structuredOutput") StructuredOutput structuredOutput,
            @JsonProperty("maxOutputTokens") long maxOutputTokens,
            @JsonProperty("temperature") Double temperature,
            @JsonProperty("reasoningEffort") String reasoningEffort) {
        this.model = model == null ? "" : model;
        this.instructions = instructions == null ? "" : instructions;
        this.messages = messages == null ? Collections.emptyList() : messages;
        this.structuredOutput = structuredOutput;
        this.maxOutputTokens = maxOutputTokens;
        this.temperature = temperature;
        this.reasoningEffort = reasoningEffort == null ? "" : reasoningEffort;
    }

    /** Validate conversation turns and the token budget before applying provider rules. */
    public void validateConversation() {
        if (messages.isEmpty())
            throw new IllegalArgumentException("at least one message is required");
        for (Message message : messages) {
            if (message == null
                    || !("user".equals(message.role) || "assistant".equals(message.role)))
                throw new IllegalArgumentException("message role must be user or assistant");
            if (message.text.isEmpty())
                throw new IllegalArgumentException("every message requires text");
        }
        if (maxOutputTokens < 0)
            throw new IllegalArgumentException("maxOutputTokens cannot be negative");
    }

    /** Check the provider-independent input, including any requested structured output schema. */
    public void validatePortableRequest() {
        validateConversation();
        if (structuredOutput != null) structuredOutput.validate();
    }

    /**
     * Return plain text unchanged or one schema-validated JSON object without its optional Markdown
     * fence.
     *
     * @param text provider answer
     * @return original plain text or the validated JSON object text
     */
    public String extractStructuredAnswer(String text) {
        return structuredOutput == null ? text : PortableSchema.extract(structuredOutput, text);
    }
}
