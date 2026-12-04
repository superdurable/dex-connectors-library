// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.figma;

import com.fasterxml.jackson.annotation.*;

import java.util.Map;

/** Selected document subtrees and file metadata. */
public final class FileNodes {
    /** File display name. */
    public final String name;

    /** Provider timestamp, or empty when absent. */
    public final String lastModified;

    /** Node documents keyed by provider node ID. */
    public final Map<String, FileNode> nodes;

    /** Construct the FileNodes value used by Dex Flows. */
    @JsonCreator
    public FileNodes(
            @JsonProperty("name") String name,
            @JsonProperty("lastModified") String lastModified,
            @JsonProperty("nodes") Map<String, FileNode> nodes) {
        this.name = name;
        this.lastModified = lastModified;
        this.nodes = nodes;
    }
}
