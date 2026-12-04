// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiyuesuo;

import com.fasterxml.jackson.annotation.*;

/** Contract metadata safe to persist in a Flow. */
public final class ContractSummary {
  /** Provider contract identifier. */
  public final String id;

  /** Documented workflow status. */
  public final String status;

  /** Construct a contract summary preserving all identifier digits. */
  @JsonCreator
  public ContractSummary(@JsonProperty("id") String id, @JsonProperty("status") String status) {
    this.id = id;
    this.status = status;
  }
}
