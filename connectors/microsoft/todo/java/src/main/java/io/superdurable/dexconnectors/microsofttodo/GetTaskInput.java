// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Select one task in a list. */
public final class GetTaskInput {
  /** Graph list ID. */
  public final String listId;
  /** Graph task ID. */
  public final String taskId;

  /** Construct the GetTaskInput value. */
  @JsonCreator
  public GetTaskInput(
      @JsonProperty("listId") String listId,
      @JsonProperty("taskId") String taskId) {
    this.listId = listId == null ? "" : listId;
    this.taskId = taskId == null ? "" : taskId;
  }
}
