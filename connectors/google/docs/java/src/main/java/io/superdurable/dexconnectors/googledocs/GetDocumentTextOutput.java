// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.annotation.*;

/** Text of the first Google Docs tab and the identity of the rendered revision. */
public final class GetDocumentTextOutput {
  /** Drive document ID. */
  public final String documentId;

  /** Document title shown in Drive. */
  public final String title;

  /** Edit revision for guarded writes, omitted for viewers. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String revisionId;

  /** Requested rendering, markdown or plainText. */
  public final String format;

  /** Rendered first-tab text, omitted on overflow and for an empty document. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String text;

  /** UTF-8 length of the returned text in bytes. */
  public final long byteCount;

  /** Whether additional top-level or child tabs exist. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final boolean hasOtherTabs;

  /** Construct a serializable document read result. */
  @JsonCreator
  public GetDocumentTextOutput(
      @JsonProperty("documentId") String documentId,
      @JsonProperty("title") String title,
      @JsonProperty("revisionId") String revisionId,
      @JsonProperty("format") String format,
      @JsonProperty("text") String text,
      @JsonProperty("byteCount") long byteCount,
      @JsonProperty("hasOtherTabs") boolean hasOtherTabs) {
    this.documentId = documentId;
    this.title = title;
    this.revisionId = revisionId;
    this.format = format;
    this.text = text;
    this.byteCount = byteCount;
    this.hasOtherTabs = hasOtherTabs;
  }
}
