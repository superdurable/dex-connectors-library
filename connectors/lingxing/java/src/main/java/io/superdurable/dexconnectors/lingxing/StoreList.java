// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lingxing;

import com.fasterxml.jackson.annotation.*;

/** The first 200 authorized stores in provider order. */
public final class StoreList {
  /** Selected store metadata. */
  public final java.util.List<Store> stores;

  /** Whether additional stores were omitted. */
  public final boolean truncated;

  /** Construct the projected StoreList value. */
  @JsonCreator
  public StoreList(
      @JsonProperty("stores") java.util.List<Store> stores,
      @JsonProperty("truncated") boolean truncated) {
    this.stores = java.util.Collections.unmodifiableList(new java.util.ArrayList<>(stores));
    this.truncated = truncated;
  }
}
