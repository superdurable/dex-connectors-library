// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.useasy;

import com.fasterxml.jackson.annotation.*;

/** One page of agents in provider order. */
public final class ListAgentsOutput {
  /** Returned agent metadata. */
  public final java.util.List<AgentSummary> agents;

  /** One-based page number. */
  public final long page;

  /** Total matching agents. */
  public final long total;

  /** Total available pages. */
  public final long totalPages;

  /** Construct one page of agents in provider order. */
  @JsonCreator
  public ListAgentsOutput(
      @JsonProperty("agents") java.util.List<AgentSummary> agents,
      @JsonProperty("page") long page,
      @JsonProperty("total") long total,
      @JsonProperty("totalPages") long totalPages) {
    this.agents = agents;
    this.page = page;
    this.total = total;
    this.totalPages = totalPages;
  }
}
