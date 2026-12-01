// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.annotation.*;

/** Lookup by provider resource name. */
public final class GetFileSearchStoreInput {
  /** Provider resource name beginning with fileSearchStores/. */
  public final String name;

  /** Construct the typed GetFileSearchStoreInput value. */
  @JsonCreator
  public GetFileSearchStoreInput(@JsonProperty("name") String name) {
    this.name = name == null ? "" : name;
  }
}
