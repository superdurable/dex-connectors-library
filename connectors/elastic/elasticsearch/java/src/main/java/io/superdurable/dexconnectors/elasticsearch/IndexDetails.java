// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.*;

/** Provider metadata for a concrete index. */
public final class IndexDetails {
  /** Concrete lowercase index name. */
  public final String index;

  /** Settings, mappings, aliases, and additional provider fields. */
  public final JsonNode metadata;

  /** Construct the IndexDetails value. */
  @JsonCreator
  public IndexDetails(
      @JsonProperty("index") String index, @JsonProperty("metadata") JsonNode metadata) {
    this.index = index == null ? "" : index;
    this.metadata = metadata;
  }

  static IndexDetails empty() {
    return new IndexDetails(null, null);
  }
}
