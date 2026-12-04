// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Metadata for accessible non-hidden indices. */
public final class IndexList {
  /** Entries sorted by index name. */
  public final List<IndexDetails> indices;

  /** Construct the IndexList value. */
  @JsonCreator
  public IndexList(@JsonProperty("indices") List<IndexDetails> indices) {
    this.indices = indices == null ? Collections.emptyList() : indices;
  }

  static IndexList empty() {
    return new IndexList(null);
  }
}
