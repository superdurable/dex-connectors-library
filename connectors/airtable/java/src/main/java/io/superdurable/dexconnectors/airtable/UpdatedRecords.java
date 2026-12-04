// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Returns the records confirmed updated by Airtable. */
public final class UpdatedRecords {
  /** Updated records in provider order. */
  public final List<Record> records;

  /** Recognized attachment warnings in provider order, omitted when empty. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final List<String> partialSuccessReasons;

  /** Restore the operation model from Dex JSON. */
  @JsonCreator
  public UpdatedRecords(
      @JsonProperty("records") List<Record> records,
      @JsonProperty("partialSuccessReasons") List<String> partialSuccessReasons) {
    this.records = records;
    this.partialSuccessReasons = partialSuccessReasons;
  }
}
