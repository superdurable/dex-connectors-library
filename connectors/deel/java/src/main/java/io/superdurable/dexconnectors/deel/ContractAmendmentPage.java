// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** ContractAmendmentPage is one bounded page of amendments. */
public final class ContractAmendmentPage {
  /** Amendments contains this page, possibly empty. */
  public final List<ContractAmendment> amendments;

  /** NextCursor is blank when there are no further pages. */
  public final String nextCursor;

  /** Construct the typed ContractAmendmentPage value. */
  @JsonCreator
  public ContractAmendmentPage(
      @JsonProperty("amendments") List<ContractAmendment> amendments,
      @JsonProperty("nextCursor") String nextCursor) {
    this.amendments = amendments == null ? Collections.emptyList() : amendments;
    this.nextCursor = nextCursor == null ? "" : nextCursor;
  }

  static ContractAmendmentPage empty() {
    return new ContractAmendmentPage(null, null);
  }
}
