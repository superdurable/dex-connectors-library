// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Identifies the index whose existence or absence was confirmed. */
public final class IndexResult {
  /** Concrete lowercase index name. */
  public final String index;

  /** Construct the IndexResult value. */
  @JsonCreator
  public IndexResult(@JsonProperty("index") String index) {
    this.index = index == null ? "" : index;
  }

  static IndexResult empty() {
    return new IndexResult(null);
  }
}
