// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** GetContractInput selects a contract by its non-secret Deel ID. */
public final class GetContractInput {
  /** ContractID is the ID shown in Deel Contracts or returned by the API. */
  public final String contractId;

  /** Construct the typed GetContractInput value. */
  @JsonCreator
  public GetContractInput(@JsonProperty("contractId") String contractId) {
    this.contractId = contractId == null ? "" : contractId;
  }
}
