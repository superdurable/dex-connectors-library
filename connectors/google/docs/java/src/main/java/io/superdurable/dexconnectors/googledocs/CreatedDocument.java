// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.util.List;

/** Metadata of a newly created or previously confirmed Google document. */
public final class CreatedDocument {
  /** Google Docs document ID, also used as its Drive file ID. */
  public final String documentId;

  /** Title reported by Drive. */
  public final String title;

  /** Parent folder IDs returned by Drive. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final List<String> parents;

  /** Browser link returned by Drive. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String webViewLink;

  /** Provider creation timestamp, absent when Drive omits it. */
  @JsonInclude(JsonInclude.Include.NON_NULL)
  public final Rfc3339NanoTimestamp createdTime;

  /** Whether an earlier attempt's document has since been moved to trash. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final boolean isTrashed;

  /** Restore a document's selected metadata from a Dex result. */
  @JsonCreator
  public CreatedDocument(
      @JsonProperty("documentId") String documentId,
      @JsonProperty("title") String title,
      @JsonProperty("parents") List<String> parents,
      @JsonProperty("webViewLink") String webViewLink,
      @JsonProperty("createdTime") Rfc3339NanoTimestamp createdTime,
      @JsonProperty("isTrashed") boolean isTrashed) {
    this.documentId = documentId;
    this.title = title;
    this.parents = parents;
    this.webViewLink = webViewLink;
    this.createdTime = createdTime;
    this.isTrashed = isTrashed;
  }
}
