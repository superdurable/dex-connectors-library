// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Select a task’s linked resources. */
public final class ListLinkedResourcesInput {
  /** Graph list ID. */
  public final String listId;
  /** Graph task ID. */
  public final String taskId;

  /** Construct the ListLinkedResourcesInput value. */
  @JsonCreator
  public ListLinkedResourcesInput(
      @JsonProperty("listId") String listId,
      @JsonProperty("taskId") String taskId) {
    this.listId = listId == null ? "" : listId;
    this.taskId = taskId == null ? "" : taskId;
  }
}
