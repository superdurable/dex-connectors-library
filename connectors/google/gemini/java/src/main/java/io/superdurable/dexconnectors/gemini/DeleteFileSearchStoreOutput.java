// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.annotation.*;

/** Confirmation of a store deletion. */
public final class DeleteFileSearchStoreOutput {
  /** Resource that Gemini deleted or confirmed was absent. */
  public final String name;

  /** Construct the DeleteFileSearchStoreOutput value. */
  @JsonCreator
  public DeleteFileSearchStoreOutput(@JsonProperty("name") String name) {
    this.name = name == null ? "" : name;
  }
}
