// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** ContractTaskList is the list of tasks for one contract. */
public final class ContractTaskList {
  /** Tasks excludes amounts, descriptions, and attachments. */
  public final List<ContractTask> tasks;

  /** Construct the typed ContractTaskList value. */
  @JsonCreator
  public ContractTaskList(@JsonProperty("tasks") List<ContractTask> tasks) {
    this.tasks = tasks == null ? Collections.emptyList() : tasks;
  }

  static ContractTaskList empty() {
    return new ContractTaskList(null);
  }
}
