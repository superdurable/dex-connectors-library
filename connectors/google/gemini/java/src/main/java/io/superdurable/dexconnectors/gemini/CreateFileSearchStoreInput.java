// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.annotation.*;

/** Description of a new File Search store. */
public final class CreateFileSearchStoreInput {
  /** Human-readable store name of up to 512 UTF-8 bytes. */
  public final String displayName;

  /** Optional embedding model resource beginning with models/. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String embeddingModel;

  /** Construct the CreateFileSearchStoreInput value. */
  @JsonCreator
  public CreateFileSearchStoreInput(
      @JsonProperty("displayName") String displayName,
      @JsonProperty("embeddingModel") String embeddingModel) {
    this.displayName = displayName == null ? "" : displayName;
    this.embeddingModel = embeddingModel == null ? "" : embeddingModel;
  }
}
