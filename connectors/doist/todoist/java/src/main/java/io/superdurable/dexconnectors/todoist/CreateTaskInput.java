// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;

/** Fields supplied when creating a task. Blank project ID selects the account's Inbox. */
public final class CreateTaskInput {
  /** Required task title. */
  public final String content;

  /** Optional description. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String description;

  /** Optional immutable project ID. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String projectId;

  /** Construct a task creation request. */
  @JsonCreator
  public CreateTaskInput(
      @JsonProperty("content") String content,
      @JsonProperty("description") String description,
      @JsonProperty("projectId") String projectId) {
    this.content = content == null ? "" : content;
    this.description = description == null ? "" : description;
    this.projectId = projectId == null ? "" : projectId;
  }
}
