// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Compare a field to exactly one typed value. */
public final class FieldEqualityFilter {
  /** Field name or ID. */
  public final String field;

  /** Optional text literal. */
  public final String text;

  /** Optional finite numeric literal. */
  public final Double number;

  /** Optional checkbox state. */
  public final Boolean checkbox;

  /** Construct the typed Airtable value. */
  @JsonCreator
  public FieldEqualityFilter(
      @JsonProperty("field") String field,
      @JsonProperty("text") String text,
      @JsonProperty("number") Double number,
      @JsonProperty("checkbox") Boolean checkbox) {
    this.field = field == null ? "" : field;
    this.text = text;
    this.number = number;
    this.checkbox = checkbox;
  }
}
