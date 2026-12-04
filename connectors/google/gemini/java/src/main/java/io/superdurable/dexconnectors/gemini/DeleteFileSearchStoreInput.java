// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.annotation.*;

/** Request to remove a File Search store. */
public final class DeleteFileSearchStoreInput {
  /** Provider-assigned resource name. */
  public final String name;

  /** Include documents in the deletion. Defaults to false. */
  public final boolean force;

  /** Construct the DeleteFileSearchStoreInput value. */
  @JsonCreator
  public DeleteFileSearchStoreInput(
      @JsonProperty("name") String name, @JsonProperty("force") boolean force) {
    this.name = name == null ? "" : name;
    this.force = force;
  }
}
