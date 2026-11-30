// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;

/** Picker selections for a recordChanged binding. */
public final class RecordChangedTriggerConfiguration {
  /** BaseId selected by the picker. */
  public final String baseId;

  /** BaseName selected by the picker. */
  public final String baseName;

  /** TableId selected by the picker. */
  public final String tableId;

  /** TableName selected by the picker. */
  public final String tableName;

  /** FieldId selected by the picker. */
  public final String fieldId;

  /** FieldName selected by the picker. */
  public final String fieldName;

  /** Restore the typed value from Dex JSON. */
  @JsonCreator
  public RecordChangedTriggerConfiguration(
      @JsonProperty("baseId") String baseId,
      @JsonProperty("baseName") String baseName,
      @JsonProperty("tableId") String tableId,
      @JsonProperty("tableName") String tableName,
      @JsonProperty("fieldId") String fieldId,
      @JsonProperty("fieldName") String fieldName) {
    if (baseId == null || !baseId.matches("app[A-Za-z0-9]{14}"))
      throw new IllegalArgumentException("Invalid recordChanged baseId");
    if (tableId == null || !tableId.matches("tbl[A-Za-z0-9]{14}"))
      throw new IllegalArgumentException("Invalid recordChanged tableId");
    if (fieldId == null || !fieldId.matches("fld[A-Za-z0-9]{14}"))
      throw new IllegalArgumentException("Invalid recordChanged fieldId");
    this.baseId = baseId;
    this.baseName = baseName == null ? "" : baseName;
    this.tableId = tableId;
    this.tableName = tableName == null ? "" : tableName;
    this.fieldId = fieldId;
    this.fieldName = fieldName == null ? "" : fieldName;
  }
}
