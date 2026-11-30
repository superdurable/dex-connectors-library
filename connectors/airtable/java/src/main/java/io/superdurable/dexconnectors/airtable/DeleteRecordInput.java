// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;

/** Identifies the record whose absence is requested. */
public final class DeleteRecordInput extends GetRecordInput {
  /** Select the base, table, and record ID. */
  @JsonCreator
  public DeleteRecordInput(
      @JsonProperty("baseId") String baseId,
      @JsonProperty("tableIdOrName") String tableIdOrName,
      @JsonProperty("recordId") String recordId) {
    super(baseId, tableIdOrName, recordId);
  }
}
