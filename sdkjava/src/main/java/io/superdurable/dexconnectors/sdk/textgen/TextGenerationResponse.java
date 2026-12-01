// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sdk.textgen;

import com.fasterxml.jackson.annotation.*;

/** Provider-neutral generateText result, including metadata for non-text branches. */
public final class TextGenerationResponse {
    /** Generated or truncated answer. Other branches carry an empty string. */
    public final String text;

    /** Validated model identifier sent to the provider. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String requestedModel;

    /** Model identifier returned by the provider. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String servedModel;

    /** Provider response identifier used in the receipt. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String responseId;

    /** Portable stop, length, contentPolicy, or refusal reason. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String finishReason;

    /** Recognized provider finish token. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String providerFinishReason;

    /** Token counts reported for this generation. */
    public final Usage usage;

    /**
     * Construct the provider-neutral query result.
     *
     * @param text Generated or truncated answer. Other branches carry an empty string.
     * @param requestedModel Validated model identifier sent to the provider.
     * @param servedModel Model identifier returned by the provider.
     * @param responseId Provider response identifier used in the receipt.
     * @param finishReason Portable stop, length, contentPolicy, or refusal reason.
     * @param providerFinishReason Recognized provider finish token.
     * @param usage Token counts reported for this generation.
     */
    @JsonCreator
    public TextGenerationResponse(
            @JsonProperty("text") String text,
            @JsonProperty("requestedModel") String requestedModel,
            @JsonProperty("servedModel") String servedModel,
            @JsonProperty("responseId") String responseId,
            @JsonProperty("finishReason") String finishReason,
            @JsonProperty("providerFinishReason") String providerFinishReason,
            @JsonProperty("usage") Usage usage) {
        this.text = text == null ? "" : text;
        this.requestedModel = requestedModel == null ? "" : requestedModel;
        this.servedModel = servedModel == null ? "" : servedModel;
        this.responseId = responseId == null ? "" : responseId;
        this.finishReason = finishReason == null ? "" : finishReason;
        this.providerFinishReason = providerFinishReason == null ? "" : providerFinishReason;
        this.usage = usage == null ? new Usage(0, 0, 0, 0, 0) : usage;
    }
}
