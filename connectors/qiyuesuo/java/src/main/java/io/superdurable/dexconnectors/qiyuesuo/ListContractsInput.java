// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiyuesuo;

import com.fasterxml.jackson.annotation.*;

/** One page of contracts to request. */
public final class ListContractsInput {
  /** Zero-based contract offset. Zero selects the first contract. */
  public final long offset;

  /** Maximum number of contracts. Zero selects twenty. */
  public final long limit;

  /** Construct one page of contracts to request. */
  @JsonCreator
  public ListContractsInput(
      @JsonProperty("offset") long offset, @JsonProperty("limit") long limit) {
    this.offset = offset;
    this.limit = limit;
  }
}
