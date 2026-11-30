// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** ContractStatus excludes worker, client, and compensation details. */
public final class ContractStatus {
  /** ID is the Deel contract ID. */
  public final String id;

  /** Type is Deel's contract type such as ongoing_time_based. */
  public final String type;

  /** Status is the contract workflow state such as in_progress. */
  public final String status;

  /** Construct the typed ContractStatus value. */
  @JsonCreator
  public ContractStatus(
      @JsonProperty("id") String id,
      @JsonProperty("type") String type,
      @JsonProperty("status") String status) {
    this.id = id == null ? "" : id;
    this.type = type == null ? "" : type;
    this.status = status == null ? "" : status;
  }

  static ContractStatus empty() {
    return new ContractStatus(null, null, null);
  }
}
