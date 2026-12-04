// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.util.Collections;
import java.util.Map;

/** A record with its UTC creation time and provider-typed cell values. */
public final class Record {
  /** Stable Airtable record ID. */
  public final String id;

  /** Creation time in UTC with up to nine fractional digits. */
  public final Rfc3339NanoTimestamp createdTime;

  /** Cell values keyed by provider field name or ID. */
  public final Map<String, JsonNode> fields;

  /** Construct a record from its wire representation. */
  @JsonCreator
  public Record(
      @JsonProperty("id") String id,
      @JsonProperty("createdTime") Rfc3339NanoTimestamp createdTime,
      @JsonProperty("fields") Map<String, JsonNode> fields) {
    this.id = id;
    this.createdTime = createdTime;
    this.fields = fields == null ? Collections.emptyMap() : fields;
  }

  static Record empty() {
    return new Record("", Rfc3339NanoTimestamp.ZERO, Collections.emptyMap());
  }
}
