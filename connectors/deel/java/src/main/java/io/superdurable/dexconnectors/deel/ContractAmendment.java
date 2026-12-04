// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** ContractAmendment is an amendment identity and workflow state without compensation details. */
public final class ContractAmendment {
  /** ID is the amendment's provider ID. */
  public final String id;

  /** Status is the amendment workflow status. */
  public final String status;

  /** SignStatus is the signature workflow status. */
  public final String signStatus;

  /** Construct the typed ContractAmendment value. */
  @JsonCreator
  public ContractAmendment(
      @JsonProperty("id") String id,
      @JsonProperty("status") String status,
      @JsonProperty("signStatus") String signStatus) {
    this.id = id == null ? "" : id;
    this.status = status == null ? "" : status;
    this.signStatus = signStatus == null ? "" : signStatus;
  }
}
