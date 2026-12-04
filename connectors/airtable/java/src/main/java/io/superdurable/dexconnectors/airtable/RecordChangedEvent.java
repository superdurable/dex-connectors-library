// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/** A record observed by polling its Last modified time field. */
public final class RecordChangedEvent {
  /** Watched base ID. */
  public final String baseId;

  /** Watched table ID. */
  public final String tableId;

  /** UTC modification time. */
  public final Rfc3339NanoTimestamp lastModifiedTime;

  /** True when creation and modification differ by at most one second. */
  public final boolean isCreatedRecord;

  /** Record with cells keyed by field name. */
  public final Record record;

  /** Restore the typed value from Dex JSON. */
  @JsonCreator
  public RecordChangedEvent(
      @JsonProperty("baseId") String baseId,
      @JsonProperty("tableId") String tableId,
      @JsonProperty("lastModifiedTime") Rfc3339NanoTimestamp lastModifiedTime,
      @JsonProperty("isCreatedRecord") boolean isCreatedRecord,
      @JsonProperty("record") Record record) {
    this.baseId = baseId;
    this.tableId = tableId;
    this.lastModifiedTime = lastModifiedTime;
    this.isCreatedRecord = isCreatedRecord;
    this.record = record;
  }
}
