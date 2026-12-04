// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.annotation.*;

/** A text part in a Gemini conversation. */
public final class Part {
  /** Nonempty text. */
  public final String text;

  /** Construct the Part value. */
  @JsonCreator
  public Part(@JsonProperty("text") String text) {
    this.text = text == null ? "" : text;
  }
}
