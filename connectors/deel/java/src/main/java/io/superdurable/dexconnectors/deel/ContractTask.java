// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** ContractTask is a task identity and workflow status without amounts or attachments. */
public final class ContractTask {
  /** ID is the task's opaque provider ID. */
  public final String id;

  /** Status is the provider's task workflow status. */
  public final String status;

  /** Construct the typed ContractTask value. */
  @JsonCreator
  public ContractTask(@JsonProperty("id") String id, @JsonProperty("status") String status) {
    this.id = id == null ? "" : id;
    this.status = status == null ? "" : status;
  }
}
