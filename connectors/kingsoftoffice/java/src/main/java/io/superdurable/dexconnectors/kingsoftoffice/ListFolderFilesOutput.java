// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftoffice;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** One page of WPS file metadata. */
public final class ListFolderFilesOutput {
  /** Files and folders in this page. */
  public final List<FileMetadata> items;

  /** Continuation token, or blank on the final page. */
  public final String nextPageToken;

  /** Construct the typed ListFolderFilesOutput value. */
  @JsonCreator
  public ListFolderFilesOutput(
      @JsonProperty("items") List<FileMetadata> items,
      @JsonProperty("nextPageToken") String nextPageToken) {
    this.items = items == null ? Collections.emptyList() : items;
    this.nextPageToken = nextPageToken == null ? "" : nextPageToken;
  }
}
