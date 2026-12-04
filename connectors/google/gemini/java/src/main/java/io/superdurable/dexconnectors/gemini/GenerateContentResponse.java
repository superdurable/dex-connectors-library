// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.annotation.*;

/** First candidate result and usage. */
public final class GenerateContentResponse {
  /** Provider response ID. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String responseId;

  /** Model version that generated the response. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String modelVersion;

  /** Visible text for generated and truncated branches. */
  public final String text;

  /** Provider finish reason. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String finishReason;

  /** Prompt block reason. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String blockReason;

  /** Reported token counts. */
  public final Usage usage;

  /** Construct the GenerateContentResponse value. */
  @JsonCreator
  public GenerateContentResponse(
      @JsonProperty("responseId") String responseId,
      @JsonProperty("modelVersion") String modelVersion,
      @JsonProperty("text") String text,
      @JsonProperty("finishReason") String finishReason,
      @JsonProperty("blockReason") String blockReason,
      @JsonProperty("usage") Usage usage) {
    this.responseId = responseId == null ? "" : responseId;
    this.modelVersion = modelVersion == null ? "" : modelVersion;
    this.text = text == null ? "" : text;
    this.finishReason = finishReason == null ? "" : finishReason;
    this.blockReason = blockReason == null ? "" : blockReason;
    this.usage = usage;
  }
}
