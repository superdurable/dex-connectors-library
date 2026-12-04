// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** ContractPage contains contract identities and workflow states without personal details. */
public final class ContractPage {
  /** Contracts is the current page, possibly empty. */
  public final List<ContractStatus> contracts;

  /** NextCursor is blank when Deel returns no continuation. */
  public final String nextCursor;

  /** Construct the typed ContractPage value. */
  @JsonCreator
  public ContractPage(
      @JsonProperty("contracts") List<ContractStatus> contracts,
      @JsonProperty("nextCursor") String nextCursor) {
    this.contracts = contracts == null ? Collections.emptyList() : contracts;
    this.nextCursor = nextCursor == null ? "" : nextCursor;
  }

  static ContractPage empty() {
    return new ContractPage(null, null);
  }
}
