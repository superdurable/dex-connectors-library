// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** TerminationReason is a provider-defined reason identifier and label. */
public final class TerminationReason {
  /** ID is the reason's provider ID. */
  public final String id;

  /** Name is the reason label. */
  public final String name;

  /** Frequency is Deel's frequency category. */
  public final String frequency;

  /** Construct the typed TerminationReason value. */
  @JsonCreator
  public TerminationReason(
      @JsonProperty("id") String id,
      @JsonProperty("name") String name,
      @JsonProperty("frequency") String frequency) {
    this.id = id == null ? "" : id;
    this.name = name == null ? "" : name;
    this.frequency = frequency == null ? "" : frequency;
  }
}
