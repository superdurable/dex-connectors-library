// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiyuesuo;

import com.fasterxml.jackson.annotation.*;

/** One page of contracts in provider order. */
public final class ListContractsOutput {
  /** Returned contract statuses. */
  public final java.util.List<ContractSummary> contracts;

  /** Total matching contracts. */
  public final long totalCount;

  /** Next offset, or zero at the end. */
  public final long nextOffset;

  /** Construct one page in provider order. */
  @JsonCreator
  public ListContractsOutput(
      @JsonProperty("contracts") java.util.List<ContractSummary> contracts,
      @JsonProperty("totalCount") long totalCount,
      @JsonProperty("nextOffset") long nextOffset) {
    this.contracts = contracts;
    this.totalCount = totalCount;
    this.nextOffset = nextOffset;
  }
}
