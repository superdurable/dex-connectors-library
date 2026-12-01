// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Document identity, revision and read-back evidence for an append or replacement. */
public final class DocumentEditOutput {
  /** Document selected for the edit. */
  public final String documentId;

  /** Current revision returned by Google. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String revisionId;

  /** Whether read-back confirmed the desired state without another write. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final boolean wasAlreadyApplied;

  /** Requested placeholders absent from the first tab. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final List<String> missingPlaceholders;

  /** Counts reported by Google for each requested substitution in input order. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final List<Replacement> replacements;

  /** Restore the result of a guarded Google Docs write. */
  @JsonCreator
  public DocumentEditOutput(
      @JsonProperty("documentId") String documentId,
      @JsonProperty("revisionId") String revisionId,
      @JsonProperty("wasAlreadyApplied") boolean wasAlreadyApplied,
      @JsonProperty("missingPlaceholders") List<String> missing,
      @JsonProperty("replacements") List<Replacement> replacements) {
    this.documentId = documentId;
    this.revisionId = revisionId;
    this.wasAlreadyApplied = wasAlreadyApplied;
    missingPlaceholders = missing == null ? Collections.emptyList() : missing;
    this.replacements = replacements == null ? Collections.emptyList() : replacements;
  }

  /** One replacement count from a completed batch. */
  public static final class Replacement {
    /** Literal placeholder submitted to Google. */
    public final String placeholder;

    /** Number of occurrences replaced. */
    public final long occurrencesChanged;

    /** Restore the provider's replacement count. */
    @JsonCreator
    public Replacement(
        @JsonProperty("placeholder") String placeholder,
        @JsonProperty("occurrencesChanged") long occurrencesChanged) {
      this.placeholder = placeholder;
      this.occurrencesChanged = occurrencesChanged;
    }
  }
}
