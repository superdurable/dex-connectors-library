// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Select a linked resource attached to a task. */
public final class GetLinkedResourceInput {
  /** Graph list ID. */
  public final String listId;
  /** Graph task ID. */
  public final String taskId;
  /** Graph linked-resource ID. */
  public final String resourceId;

  /** Construct the GetLinkedResourceInput value. */
  @JsonCreator
  public GetLinkedResourceInput(
      @JsonProperty("listId") String listId,
      @JsonProperty("taskId") String taskId,
      @JsonProperty("resourceId") String resourceId) {
    this.listId = listId == null ? "" : listId;
    this.taskId = taskId == null ? "" : taskId;
    this.resourceId = resourceId == null ? "" : resourceId;
  }
}
