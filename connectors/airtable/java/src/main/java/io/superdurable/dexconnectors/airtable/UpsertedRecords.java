// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Returns the records confirmed upserted by Airtable. */
public final class UpsertedRecords {
  /** Written records in provider order. */
  public final List<Record> records;

  /** Records created by the answered request. */
  public final List<String> createdRecordIds;

  /** Records updated by the answered request. */
  public final List<String> updatedRecordIds;

  /** Recognized attachment warnings in provider order, omitted when empty. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final List<String> partialSuccessReasons;

  /** Restore the operation model from Dex JSON. */
  @JsonCreator
  public UpsertedRecords(
      @JsonProperty("records") List<Record> records,
      @JsonProperty("createdRecordIds") List<String> createdRecordIds,
      @JsonProperty("updatedRecordIds") List<String> updatedRecordIds,
      @JsonProperty("partialSuccessReasons") List<String> partialSuccessReasons) {
    this.createdRecordIds = createdRecordIds;
    this.updatedRecordIds = updatedRecordIds;
    this.records = records;
    this.partialSuccessReasons = partialSuccessReasons;
  }
}
