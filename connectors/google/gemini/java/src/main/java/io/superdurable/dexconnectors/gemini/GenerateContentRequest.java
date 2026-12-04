// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.util.*;

/** Input to a single billed Gemini generation. */
public final class GenerateContentRequest {
  /** Model ID override, or blank to use the connection setting. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String model;

  /** Optional system instruction. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String systemInstruction;

  /** Conversation turns in chronological order. */
  public final List<Content> contents;

  /** Optional response MIME type. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String responseMimeType;

  /** Optional structured-output schema. Implies application/json. */
  @JsonInclude(JsonInclude.Include.NON_NULL)
  public final ObjectNode responseJsonSchema;

  /** Optional sampling temperature between zero and two. */
  @JsonInclude(JsonInclude.Include.NON_NULL)
  public final Double temperature;

  /** Maximum output tokens including thought tokens. Zero uses the provider default. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final long maxOutputTokens;

  /** Thinking token budget. Null uses the provider default and -1 selects dynamic budgeting. */
  @JsonInclude(JsonInclude.Include.NON_NULL)
  public final Long thinkingBudget;

  /** Construct the GenerateContentRequest value. */
  @JsonCreator
  public GenerateContentRequest(
      @JsonProperty("model") String model,
      @JsonProperty("systemInstruction") String systemInstruction,
      @JsonProperty("contents") List<Content> contents,
      @JsonProperty("responseMimeType") String responseMimeType,
      @JsonProperty("responseJsonSchema") ObjectNode responseJsonSchema,
      @JsonProperty("temperature") Double temperature,
      @JsonProperty("maxOutputTokens") long maxOutputTokens,
      @JsonProperty("thinkingBudget") Long thinkingBudget) {
    this.model = model == null ? "" : model;
    this.systemInstruction = systemInstruction == null ? "" : systemInstruction;
    this.contents =
        contents == null
            ? Collections.emptyList()
            : Collections.unmodifiableList(new ArrayList<>(contents));
    this.responseMimeType = responseMimeType == null ? "" : responseMimeType;
    this.responseJsonSchema = responseJsonSchema;
    this.temperature = temperature;
    this.maxOutputTokens = maxOutputTokens;
    this.thinkingBudget = thinkingBudget;
  }
}
