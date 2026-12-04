// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** A conversation turn in provider order. */
public final class Content {
  /** User, model, or blank. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String role;

  /** Ordered text parts. */
  public final List<Part> parts;

  /** Construct the Content value. */
  @JsonCreator
  public Content(@JsonProperty("role") String role, @JsonProperty("parts") List<Part> parts) {
    this.role = role == null ? "" : role;
    this.parts =
        parts == null
            ? Collections.emptyList()
            : Collections.unmodifiableList(new ArrayList<>(parts));
  }
}
