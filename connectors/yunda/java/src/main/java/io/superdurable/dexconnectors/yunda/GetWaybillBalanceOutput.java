// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.yunda;

import com.fasterxml.jackson.annotation.*;

/** Remaining ordinary Baima waybills. */
public final class GetWaybillBalanceOutput {
  /** Remaining free waybills. */
  public final long freeCount;

  /** Remaining paid waybills. */
  public final long paidCount;

  /** Restore the reported free and paid balances. */
  @JsonCreator
  public GetWaybillBalanceOutput(
      @JsonProperty("freeCount") long freeCount, @JsonProperty("paidCount") long paidCount) {
    this.freeCount = freeCount;
    this.paidCount = paidCount;
  }
}
