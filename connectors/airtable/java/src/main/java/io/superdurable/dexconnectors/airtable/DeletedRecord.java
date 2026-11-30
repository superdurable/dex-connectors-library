// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;

/** Identifies the record confirmed deleted or already absent. */
public final class DeletedRecord {
  /** Stable Airtable record ID. */
  public final String recordId;

  /** Restore a deletion result. */
  @JsonCreator
  public DeletedRecord(@JsonProperty("recordId") String recordId) {
    this.recordId = recordId;
  }
}
