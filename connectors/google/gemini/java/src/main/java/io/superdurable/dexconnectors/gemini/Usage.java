// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.annotation.*;

/** Token counts reported by Gemini. */
public final class Usage {
  /** Prompt tokens. */
  public final long promptTokens;

  /** Candidate tokens. */
  public final long candidateTokens;

  /** Thought tokens. */
  public final long thoughtsTokens;

  /** Cached subset of the prompt tokens. */
  public final long cachedContentTokens;

  /** Total reported tokens. */
  public final long totalTokens;

  /** Construct the Usage value. */
  @JsonCreator
  public Usage(
      @JsonProperty("promptTokens") long promptTokens,
      @JsonProperty("candidateTokens") long candidateTokens,
      @JsonProperty("thoughtsTokens") long thoughtsTokens,
      @JsonProperty("cachedContentTokens") long cachedContentTokens,
      @JsonProperty("totalTokens") long totalTokens) {
    this.promptTokens = promptTokens;
    this.candidateTokens = candidateTokens;
    this.thoughtsTokens = thoughtsTokens;
    this.cachedContentTokens = cachedContentTokens;
    this.totalTokens = totalTokens;
  }
}
