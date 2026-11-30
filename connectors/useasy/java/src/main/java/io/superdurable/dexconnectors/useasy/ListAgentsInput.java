// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.useasy;

import com.fasterxml.jackson.annotation.*;

/** One page of contact center agents to request. */
public final class ListAgentsInput {
  /** One-based page number. Zero selects the first page. */
  public final long page;

  /** Maximum number of agents. Zero selects twenty. */
  public final long pageSize;

  /** Construct one page of contact center agents to request. */
  @JsonCreator
  public ListAgentsInput(@JsonProperty("page") long page, @JsonProperty("pageSize") long pageSize) {
    this.page = page;
    this.pageSize = pageSize;
  }
}
