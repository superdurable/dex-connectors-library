// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** ListContractTasksInput selects tasks for one contract. */
public final class ListContractTasksInput {
  /** ContractID is the non-secret contract ID from Deel Contracts. */
  public final String contractId;

  /** Construct the typed ListContractTasksInput value. */
  @JsonCreator
  public ListContractTasksInput(@JsonProperty("contractId") String contractId) {
    this.contractId = contractId == null ? "" : contractId;
  }
}
