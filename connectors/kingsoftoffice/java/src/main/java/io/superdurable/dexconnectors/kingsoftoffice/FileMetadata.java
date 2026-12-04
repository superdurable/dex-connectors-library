// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftoffice;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** One WPS file or folder, without file contents. */
public final class FileMetadata {
  /** WPS file identifier. */
  public final String id;

  /** File or folder name. */
  public final String name;

  /** Provider file type. */
  public final String type;

  /** Size in bytes. */
  public final long sizeBytes;

  /** Construct the typed FileMetadata value. */
  @JsonCreator
  public FileMetadata(
      @JsonProperty("id") String id,
      @JsonProperty("name") String name,
      @JsonProperty("type") String type,
      @JsonProperty("sizeBytes") long sizeBytes) {
    this.id = id == null ? "" : id;
    this.name = name == null ? "" : name;
    this.type = type == null ? "" : type;
    this.sizeBytes = sizeBytes;
  }
}
