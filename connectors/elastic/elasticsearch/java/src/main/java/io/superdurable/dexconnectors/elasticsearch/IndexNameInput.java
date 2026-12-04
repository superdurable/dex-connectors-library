// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Identifies one concrete Elasticsearch index. */
public final class IndexNameInput {
  /** Concrete lowercase index name. */
  public final String index;

  /** Construct the IndexNameInput value. */
  @JsonCreator
  public IndexNameInput(@JsonProperty("index") String index) {
    this.index = index == null ? "" : index;
  }

  static IndexNameInput empty() {
    return new IndexNameInput(null);
  }
}
