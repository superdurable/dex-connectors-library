// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** A Microsoft To Do task. */
public final class Task {
  /** Stable task ID. */
  public final String id;
  /** Task title. */
  public final String title;
  /** Provider task status. */
  public final String status;

  /** Construct the Task value. */
  @JsonCreator
  public Task(
      @JsonProperty("id") String id,
      @JsonProperty("title") String title,
      @JsonProperty("status") String status) {
    this.id = id == null ? "" : id;
    this.title = title == null ? "" : title;
    this.status = status == null ? "" : status;
  }
}
