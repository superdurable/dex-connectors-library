// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftoffice;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Selects a drive folder and optional continuation. */
public final class ListFolderFilesInput {
  /** WPS drive ID. */
  public final String driveId;

  /** Folder ID, or 0 for the drive root. */
  public final String parentId;

  /** Cursor from the preceding page, or blank for the first page. */
  public final String pageToken;

  /** Construct the typed ListFolderFilesInput value. */
  @JsonCreator
  public ListFolderFilesInput(
      @JsonProperty("driveId") String driveId,
      @JsonProperty("parentId") String parentId,
      @JsonProperty("pageToken") String pageToken) {
    this.driveId = driveId == null ? "" : driveId;
    this.parentId = parentId == null ? "" : parentId;
    this.pageToken = pageToken == null ? "" : pageToken;
  }
}
