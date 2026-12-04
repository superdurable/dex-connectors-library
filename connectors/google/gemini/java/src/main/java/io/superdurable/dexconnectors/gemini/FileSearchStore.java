// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.annotation.*;

/** Identity and selected metadata for a Gemini store. */
public final class FileSearchStore {
  /** Stable resource name. */
  public final String name;

  /** Display name chosen at creation. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String displayName;

  /** Embedding model when supplied. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String embeddingModel;

  /** Provider creation timestamp. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String createTime;

  /** Construct the typed FileSearchStore value. */
  @JsonCreator
  public FileSearchStore(
      @JsonProperty("name") String name,
      @JsonProperty("displayName") String displayName,
      @JsonProperty("embeddingModel") String embeddingModel,
      @JsonProperty("createTime") String createTime) {
    this.name = name == null ? "" : name;
    this.displayName = displayName == null ? "" : displayName;
    this.embeddingModel = embeddingModel == null ? "" : embeddingModel;
    this.createTime = createTime == null ? "" : createTime;
  }
}
