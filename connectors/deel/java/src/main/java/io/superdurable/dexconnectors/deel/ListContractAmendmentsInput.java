// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** ListContractAmendmentsInput selects one page of a contract's amendments. */
public final class ListContractAmendmentsInput {
  /** ContractID is the contract ID from Deel Contracts. */
  public final String contractId;

  /** Cursor is the previous page's opaque cursor; blank starts at the first page. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final String cursor;

  /** Limit is 1 through 100; zero uses Deel's default of 20. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final long limit;

  /** Construct the typed ListContractAmendmentsInput value. */
  @JsonCreator
  public ListContractAmendmentsInput(
      @JsonProperty("contractId") String contractId,
      @JsonProperty("cursor") String cursor,
      @JsonProperty("limit") long limit) {
    this.contractId = contractId == null ? "" : contractId;
    this.cursor = cursor == null ? "" : cursor;
    this.limit = limit;
  }
}
